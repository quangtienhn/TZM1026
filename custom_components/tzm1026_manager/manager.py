"""Storage + business logic: people <-> fingerprint IDs, scan history, enroll flow."""
from __future__ import annotations

import logging
import time
import uuid
from typing import Any

from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.helpers.storage import Store

from .const import (
    DEFAULT_MAX_RECORDS,
    DEFAULT_RETENTION_DAYS,
    ENROLL_PENDING_SECONDS,
    EVENT_FP_ENROLLED,
    EVENT_FP_LOCKOUT,
    EVENT_FP_MATCHED,
    EVENT_FP_NO_MATCH,
    EVENT_SCAN,
    KIND_ENROLLED,
    KIND_LOCKOUT,
    KIND_MATCH,
    KIND_NO_MATCH,
    SIGNAL_CHANGED,
    STORAGE_KEY,
    STORAGE_VERSION,
)

_LOGGER = logging.getLogger(__name__)

# Firmware status strings (tzm1026.cpp) used as a fallback / cleanup signal.
STATUS_ENROLL_OK = "Đăng ký thành công"
STATUS_DELETED_ONE = "Đã xóa vân tay"
STATUS_DELETED_ALL = "Đã xóa hết"

DEDUPE_ENROLL_SECONDS = 10


class ManagerError(Exception):
    """Raised for user-facing validation errors (message goes to the panel)."""


def _to_id(value: Any) -> int | None:
    try:
        n = int(float(value))
    except (TypeError, ValueError):
        return None
    return n if 1 <= n <= 65535 else None


class TZM1026Manager:
    def __init__(self, hass: HomeAssistant, device_id: str, entities: dict[str, str] | None = None,
                 retention_days: int = DEFAULT_RETENTION_DAYS, max_records: int = DEFAULT_MAX_RECORDS) -> None:
        self.hass = hass
        self.device_id = device_id
        self._entities = entities or {}
        self.retention_days = retention_days
        self.max_records = max_records
        self._store: Store = Store(hass, STORAGE_VERSION, STORAGE_KEY)
        self.people: dict[str, dict[str, Any]] = {}
        self.records: list[dict[str, Any]] = []
        self._pending: dict[str, Any] | None = None
        self._last_enrolled: tuple[int, float] | None = None
        self._unsubs: list = []

    # ---------------------------------------------------------------- lifecycle
    async def async_load(self) -> None:
        data = await self._store.async_load() or {}
        self.people = data.get("people", {})
        self.records = data.get("records", [])
        self._prune()

    @callback
    def async_start(self) -> None:
        bus = self.hass.bus
        self._unsubs += [
            bus.async_listen(EVENT_FP_MATCHED, self._on_matched),
            bus.async_listen(EVENT_FP_NO_MATCH, self._on_no_match),
            bus.async_listen(EVENT_FP_LOCKOUT, self._on_lockout),
            bus.async_listen(EVENT_FP_ENROLLED, self._on_enrolled_event),
        ]
        self.watch_entities(self._entities)

    @callback
    def watch_entities(self, entities: dict[str, str]) -> None:
        """Fallback: follow the status text sensor (works without any ESPHome change)."""
        self._entities = entities
        status = entities.get("status")
        if status:
            self._unsubs.append(async_track_state_change_event(self.hass, [status], self._on_status_change))

    async def async_stop(self) -> None:
        for unsub in self._unsubs:
            unsub()
        self._unsubs.clear()
        await self._store.async_save(self._data())

    def _data(self) -> dict[str, Any]:
        return {"people": self.people, "records": self.records}

    @callback
    def _changed(self, save: bool = True) -> None:
        if save:
            self._store.async_delay_save(self._data, 10)
        async_dispatcher_send(self.hass, SIGNAL_CHANGED)

    @callback
    def update_settings(self, retention_days: int, max_records: int) -> None:
        self.retention_days = retention_days
        self.max_records = max_records
        self._prune()
        self._changed()

    # ---------------------------------------------------------------- helpers
    def person_by_id(self, finger_id: int | None) -> tuple[str | None, dict[str, Any] | None]:
        if finger_id is None:
            return None, None
        for pid, p in self.people.items():
            if finger_id in p["ids"]:
                return pid, p
        return None, None

    def _is_ours(self, event: Event) -> bool:
        dev = event.data.get("device_id")
        return dev is None or dev == self.device_id

    def _add_record(self, kind: str, finger_id: int | None) -> dict[str, Any]:
        rec = {"ts": int(time.time() * 1000), "kind": kind, "finger_id": finger_id}
        self.records.append(rec)
        self._prune()
        return rec

    def _prune(self) -> None:
        cutoff = (time.time() - self.retention_days * 86400) * 1000
        self.records = [r for r in self.records if r["ts"] >= cutoff]
        if len(self.records) > self.max_records:
            self.records = self.records[-self.max_records:]

    # ---------------------------------------------------------------- device events
    @callback
    def _on_matched(self, event: Event) -> None:
        if not self._is_ours(event):
            return
        fid = _to_id(event.data.get("finger_id"))
        if fid is None:
            return
        self._add_record(KIND_MATCH, fid)
        pid, person = self.person_by_id(fid)
        self.hass.bus.async_fire(EVENT_SCAN, {
            "kind": KIND_MATCH, "finger_id": fid, "person_id": pid,
            "name": person["name"] if person else None, "known": person is not None,
        })
        self._changed()

    @callback
    def _on_no_match(self, event: Event) -> None:
        if not self._is_ours(event):
            return
        self._add_record(KIND_NO_MATCH, None)
        self.hass.bus.async_fire(EVENT_SCAN, {"kind": KIND_NO_MATCH, "finger_id": None, "name": None, "known": False})
        self._changed()

    @callback
    def _on_lockout(self, event: Event) -> None:
        if not self._is_ours(event):
            return
        self._add_record(KIND_LOCKOUT, None)
        self.hass.bus.async_fire(EVENT_SCAN, {"kind": KIND_LOCKOUT, "finger_id": None, "name": None, "known": False})
        self._changed()

    @callback
    def _on_enrolled_event(self, event: Event) -> None:
        if not self._is_ours(event):
            return
        fid = _to_id(event.data.get("finger_id"))
        if fid is not None:
            self._handle_enrolled(fid)

    @callback
    def _on_status_change(self, event: Event) -> None:
        new = event.data.get("new_state")
        old = event.data.get("old_state")
        if new is None or (old is not None and old.state == new.state):
            return
        if new.state == STATUS_ENROLL_OK:
            fid = self._last_id_from_sensor()
            if fid is not None:
                self._handle_enrolled(fid)
        elif new.state == STATUS_DELETED_ONE:
            fid = self._last_id_from_sensor()
            if fid is not None:
                self._forget_id(fid)
        elif new.state == STATUS_DELETED_ALL:
            self._forget_all_ids()

    def _last_id_from_sensor(self) -> int | None:
        eid = self._entities.get("last_id")
        st = self.hass.states.get(eid) if eid else None
        return _to_id(st.state) if st else None

    @callback
    def _handle_enrolled(self, fid: int) -> None:
        now = time.time()
        if self._last_enrolled and self._last_enrolled[0] == fid and now - self._last_enrolled[1] < DEDUPE_ENROLL_SECONDS:
            return  # event + status fallback both fired
        self._last_enrolled = (fid, now)
        self._add_record(KIND_ENROLLED, fid)
        pending = self._pending
        self._pending = None
        if pending and pending["expires"] >= now and pending["person_id"] in self.people:
            self._assign(fid, pending["person_id"])
        self._changed()

    @callback
    def _forget_id(self, fid: int) -> None:
        """ID removed from the module -> drop mapping, else a re-used ID would inherit the old name."""
        changed = False
        for p in self.people.values():
            if fid in p["ids"]:
                p["ids"].remove(fid)
                changed = True
        if changed:
            self._changed()

    @callback
    def _forget_all_ids(self) -> None:
        for p in self.people.values():
            p["ids"] = []
        self._changed()

    # ---------------------------------------------------------------- mutations (panel)
    def _assign(self, fid: int, person_id: str | None) -> None:
        for p in self.people.values():
            if fid in p["ids"]:
                p["ids"].remove(fid)
        if person_id is not None:
            self.people[person_id]["ids"].append(fid)
            self.people[person_id]["ids"].sort()

    @staticmethod
    def _clean_name(name: Any) -> str:
        name = " ".join(str(name or "").split())
        if not name:
            raise ManagerError("Tên không được để trống")
        if len(name) > 60:
            raise ManagerError("Tên tối đa 60 ký tự")
        return name

    def _check_name_free(self, name: str, except_id: str | None = None) -> None:
        for pid, p in self.people.items():
            if pid != except_id and p["name"].casefold() == name.casefold():
                raise ManagerError(f"Đã có người tên “{p['name']}”")

    def person_add(self, name: str, ids: list[Any] | None = None) -> str:
        name = self._clean_name(name)
        self._check_name_free(name)
        pid = uuid.uuid4().hex[:12]
        self.people[pid] = {"name": name, "ids": []}
        for raw in ids or []:
            fid = _to_id(raw)
            if fid is None:
                raise ManagerError(f"ID không hợp lệ: {raw}")
            self._assign(fid, pid)
        self._changed()
        return pid

    def person_rename(self, person_id: str, name: str) -> None:
        self._require(person_id)
        name = self._clean_name(name)
        self._check_name_free(name, person_id)
        self.people[person_id]["name"] = name
        self._changed()

    def person_delete(self, person_id: str) -> None:
        self._require(person_id)
        if self._pending and self._pending["person_id"] == person_id:
            self._pending = None
        del self.people[person_id]
        self._changed()

    def id_assign(self, finger_id: Any, person_id: str | None) -> None:
        fid = _to_id(finger_id)
        if fid is None:
            raise ManagerError("ID không hợp lệ (1–65535)")
        if person_id is not None:
            self._require(person_id)
        self._assign(fid, person_id)
        self._changed()

    def _require(self, person_id: str) -> None:
        if person_id not in self.people:
            raise ManagerError("Không tìm thấy người này")

    def records_clear(self) -> None:
        self.records = []
        self._changed()

    # ---------------------------------------------------------------- enroll flow
    async def async_enroll_start(self, person_id: str) -> None:
        self._require(person_id)
        eid = self._entities.get("enroll")
        if not eid:
            raise ManagerError("Không tìm thấy nút TM1026 Enroll trên thiết bị")
        self._pending = {"person_id": person_id, "expires": time.time() + ENROLL_PENDING_SECONDS}
        self._changed(save=False)
        await self.hass.services.async_call("button", "press", {"entity_id": eid}, blocking=True)

    async def async_enroll_cancel(self) -> None:
        self._pending = None
        self._changed(save=False)
        eid = self._entities.get("cancel")
        if eid:
            await self.hass.services.async_call("button", "press", {"entity_id": eid}, blocking=True)

    # ---------------------------------------------------------------- read model
    def snapshot(self) -> dict[str, Any]:
        now_ms = int(time.time() * 1000)
        if self._pending and self._pending["expires"] < time.time():
            self._pending = None

        by_id: dict[int, dict[str, Any]] = {}
        for r in self.records:
            fid = r["finger_id"]
            if fid is None or r["kind"] not in (KIND_MATCH, KIND_ENROLLED):
                continue
            s = by_id.setdefault(fid, {"count": 0, "last": 0})
            if r["kind"] == KIND_MATCH:
                s["count"] += 1
            s["last"] = max(s["last"], r["ts"])

        people = []
        for pid, p in self.people.items():
            stats = [by_id.get(i, {"count": 0, "last": 0}) for i in p["ids"]]
            people.append({
                "id": pid, "name": p["name"], "ids": list(p["ids"]),
                "count": sum(s["count"] for s in stats), "last": max([s["last"] for s in stats], default=0),
            })
        people.sort(key=lambda x: x["name"].casefold())

        mapped = {i for p in self.people.values() for i in p["ids"]}
        unmapped = sorted(
            ({"finger_id": fid, "count": s["count"], "last": s["last"]} for fid, s in by_id.items() if fid not in mapped),
            key=lambda x: -x["last"],
        )

        records = []
        for r in reversed(self.records):  # newest first; names resolved NOW -> renames apply to old records
            pid, person = self.person_by_id(r["finger_id"])
            records.append({**r, "person_id": pid, "name": person["name"] if person else None})

        day = now_ms - 86400_000
        week = now_ms - 7 * 86400_000
        stats = {
            "total": len(self.records),
            "no_match_24h": sum(1 for r in self.records if r["kind"] == KIND_NO_MATCH and r["ts"] >= day),
            "match_24h": sum(1 for r in self.records if r["kind"] == KIND_MATCH and r["ts"] >= day),
            "lockout_7d": sum(1 for r in self.records if r["kind"] == KIND_LOCKOUT and r["ts"] >= week),
            "unmapped_ids": len(unmapped),
        }
        pending = None
        if self._pending:
            pending = {"person_id": self._pending["person_id"],
                       "seconds_left": max(0, int(self._pending["expires"] - time.time()))}
        return {"people": people, "unmapped": unmapped, "records": records, "stats": stats, "pending": pending,
                "settings": {"retention_days": self.retention_days, "max_records": self.max_records}}
