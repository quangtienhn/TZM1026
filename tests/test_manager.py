"""Regression tests for TZM1026Manager business logic (Wave 4 B1/B2/B3).

Imports the real manager module with minimal homeassistant stubs, then
exercises event filtering, pending enrollment, ID mapping, pruning and
mutations with a fake hass. No HAOS, no hardware needed.
Run from the repository root:  python -B -m unittest discover -s tests -t .
"""
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

# --- minimal homeassistant stubs (must exist before importing manager) ---
ha = types.ModuleType("homeassistant")
core = types.ModuleType("homeassistant.core")
helpers = types.ModuleType("homeassistant.helpers")
helpers.__path__ = []
dispatcher_mod = types.ModuleType("homeassistant.helpers.dispatcher")
event_mod = types.ModuleType("homeassistant.helpers.event")
storage_mod = types.ModuleType("homeassistant.helpers.storage")
device_reg_mod = types.ModuleType("homeassistant.helpers.device_registry")
entity_reg_mod = types.ModuleType("homeassistant.helpers.entity_registry")
util_mod = types.ModuleType("homeassistant.util")


class Event:
    def __init__(self, data):
        self.data = data


class HomeAssistant:
    pass


def _callback(func):
    return func


core.Event = Event
core.HomeAssistant = HomeAssistant
core.callback = _callback

DISPATCHED = []


def async_dispatcher_send(hass, signal, *args):
    DISPATCHED.append((signal, args))


dispatcher_mod.async_dispatcher_send = async_dispatcher_send

TRACKED = []


def async_track_state_change_event(hass, entity_ids, action):
    TRACKED.append((entity_ids, action))

    def unsub():
        TRACKED.remove((entity_ids, action))

    return unsub


event_mod.async_track_state_change_event = async_track_state_change_event


class Store:
    def __init__(self, hass, version, key):
        self.hass = hass
        self.version = version
        self.key = key
        self.saved = None

    async def async_load(self):
        return {}

    async def async_save(self, data):
        self.saved = data

    def async_delay_save(self, data_fn, delay):
        pass


storage_mod.Store = Store

ha.__path__ = []

device_reg_mod.async_get = lambda hass: None
entity_reg_mod.async_get = lambda hass: None
entity_reg_mod.async_entries_for_device = lambda reg, dev_id: []
util_mod.slugify = lambda s: s

sys.modules.update(
    {
        "homeassistant": ha,
        "homeassistant.core": core,
        "homeassistant.helpers": helpers,
        "homeassistant.helpers.dispatcher": dispatcher_mod,
        "homeassistant.helpers.event": event_mod,
        "homeassistant.helpers.storage": storage_mod,
        "homeassistant.helpers.device_registry": device_reg_mod,
        "homeassistant.helpers.entity_registry": entity_reg_mod,
        "homeassistant.util": util_mod,
    }
)

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _pkgloader import load  # noqa: E402

const_mod = load("const")
load("entities")  # noqa: F841  (imported for completeness; manager does not need it)
mgr = load("manager")

ENROLL_PENDING_SECONDS = const_mod.ENROLL_PENDING_SECONDS
EVENT_FP_ENROLLED = const_mod.EVENT_FP_ENROLLED
EVENT_FP_LOCKOUT = const_mod.EVENT_FP_LOCKOUT
EVENT_FP_MATCHED = const_mod.EVENT_FP_MATCHED
EVENT_FP_NO_MATCH = const_mod.EVENT_FP_NO_MATCH
EVENT_SCAN = const_mod.EVENT_SCAN
KIND_ENROLLED = const_mod.KIND_ENROLLED
KIND_LOCKOUT = const_mod.KIND_LOCKOUT
KIND_MATCH = const_mod.KIND_MATCH
KIND_NO_MATCH = const_mod.KIND_NO_MATCH
SIGNAL_CHANGED = const_mod.SIGNAL_CHANGED
DEDUPE_ENROLL_SECONDS = mgr.DEDUPE_ENROLL_SECONDS
ManagerError = mgr.ManagerError
TZM1026Manager = mgr.TZM1026Manager


class FakeState:
    def __init__(self, state):
        self.state = state


class FakeStates:
    def __init__(self):
        self._d = {}

    def get(self, eid):
        return self._d.get(eid)

    def set(self, eid, state):
        self._d[eid] = FakeState(state)


class FakeBus:
    def __init__(self):
        self.fired = []
        self.listened = []

    def async_fire(self, event_type, data):
        self.fired.append((event_type, data))

    def async_listen(self, event_type, cb):
        self.listened.append((event_type, cb))
        return lambda: None


class FakeServices:
    def __init__(self):
        self.calls = []

    async def async_call(self, domain, service, data, blocking=None):
        self.calls.append((domain, service, data, blocking))


class FakeHass:
    def __init__(self):
        self.bus = FakeBus()
        self.states = FakeStates()
        self.services = FakeServices()


class FakeClock:
    def __init__(self, now=1_700_000_000.0):
        self.now = now

    def time(self):
        return self.now


def make_manager(clock, entities=None, **kw):
    hass = FakeHass()
    m = TZM1026Manager(hass, "dev1", entities or {}, **kw)
    return hass, m


class ToIdTest(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(mgr._to_id(1), 1)
        self.assertEqual(mgr._to_id("5"), 5)
        self.assertEqual(mgr._to_id(5.0), 5)
        self.assertEqual(mgr._to_id(65535), 65535)

    def test_invalid(self):
        for bad in (0, -1, 65536, "abc", None, "", "1.5x"):
            self.assertIsNone(mgr._to_id(bad), bad)


class IsOursTest(unittest.TestCase):
    def test_missing_device_id_accepted(self):
        _, m = make_manager(FakeClock())
        self.assertTrue(m._is_ours(Event({})))
        self.assertTrue(m._is_ours(Event({"finger_id": 3})))

    def test_matching_device_id_accepted(self):
        _, m = make_manager(FakeClock())
        self.assertTrue(m._is_ours(Event({"device_id": "dev1"})))

    def test_foreign_device_id_rejected(self):
        _, m = make_manager(FakeClock())
        self.assertFalse(m._is_ours(Event({"device_id": "other"})))


class MatchedTest(unittest.TestCase):
    def setUp(self):
        DISPATCHED.clear()

    def test_records_and_fires_scan_unmapped(self):
        hass, m = make_manager(FakeClock())
        m._on_matched(Event({"finger_id": 7}))
        self.assertEqual(len(m.records), 1)
        self.assertEqual(m.records[0]["kind"], KIND_MATCH)
        self.assertEqual(m.records[0]["finger_id"], 7)
        kinds = [e[0] for e in hass.bus.fired]
        self.assertIn(EVENT_SCAN, kinds)
        payload = hass.bus.fired[0][1]
        self.assertEqual(payload["finger_id"], 7)
        self.assertFalse(payload["known"])
        self.assertIsNone(payload["person_id"])

    def test_known_person_resolved(self):
        hass, m = make_manager(FakeClock())
        pid = m.person_add("An", ids=[7])
        m._on_matched(Event({"finger_id": 7}))
        payload = hass.bus.fired[0][1]
        self.assertTrue(payload["known"])
        self.assertEqual(payload["person_id"], pid)
        self.assertEqual(payload["name"], "An")

    def test_invalid_fid_ignored(self):
        hass, m = make_manager(FakeClock())
        m._on_matched(Event({"finger_id": "x"}))
        m._on_matched(Event({}))
        self.assertEqual(m.records, [])
        self.assertEqual(hass.bus.fired, [])

    def test_zero_finger_id_ignored(self):
        # A success ACK carrying user_id=0 is outside the manager's 1..65535
        # contract. Do not create history or a scan event for it.
        hass, m = make_manager(FakeClock())
        m._on_matched(Event({"finger_id": 0}))
        self.assertEqual(m.records, [])
        self.assertEqual(hass.bus.fired, [])

    def test_foreign_device_ignored(self):
        hass, m = make_manager(FakeClock())
        m._on_matched(Event({"finger_id": 7, "device_id": "other"}))
        self.assertEqual(m.records, [])


class NoMatchLockoutTest(unittest.TestCase):
    def test_records(self):
        _, m = make_manager(FakeClock())
        m._on_no_match(Event({}))
        m._on_lockout(Event({}))
        self.assertEqual([r["kind"] for r in m.records], [KIND_NO_MATCH, KIND_LOCKOUT])
        self.assertIsNone(m.records[0]["finger_id"])


class EnrolledFlowTest(unittest.TestCase):
    def test_pending_assign(self):
        clock = FakeClock()
        with mock.patch.object(mgr, "time", clock):
            _, m = make_manager(clock)
            pid = m.person_add("Binh")
            m._pending = {"person_id": pid, "expires": clock.now + ENROLL_PENDING_SECONDS}
            m._on_enrolled_event(Event({"finger_id": 9}))
            self.assertIn(9, m.people[pid]["ids"])
            self.assertIsNone(m._pending)
            self.assertEqual(m.records[-1]["kind"], KIND_ENROLLED)

    def test_expired_pending_not_assigned(self):
        clock = FakeClock()
        with mock.patch.object(mgr, "time", clock):
            _, m = make_manager(clock)
            pid = m.person_add("Binh")
            m._pending = {"person_id": pid, "expires": clock.now - 1}
            m._on_enrolled_event(Event({"finger_id": 9}))
            self.assertNotIn(9, m.people[pid]["ids"])
            self.assertEqual(m.records[-1]["kind"], KIND_ENROLLED)

    def test_dedupe_event_plus_status(self):
        clock = FakeClock()
        with mock.patch.object(mgr, "time", clock):
            _, m = make_manager(clock)
            m._on_enrolled_event(Event({"finger_id": 9}))
            m._on_enrolled_event(Event({"finger_id": 9}))
            enrolled = [r for r in m.records if r["kind"] == KIND_ENROLLED]
            self.assertEqual(len(enrolled), 1)
            self.assertEqual(DEDUPE_ENROLL_SECONDS, 10)

    def test_invalid_fid_ignored(self):
        _, m = make_manager(FakeClock())
        m._on_enrolled_event(Event({"finger_id": 0}))
        self.assertEqual(m.records, [])

    def test_enrolled_records_and_assigns_without_scan_event(self):
        # Contract read from manager._handle_enrolled: records KIND_ENROLLED +
        # assigns a live pending, but does NOT fire tzm1026_manager_scan
        # (unlike _on_matched). Locks the behavior, does not judge it.
        clock = FakeClock()
        with mock.patch.object(mgr, "time", clock):
            hass, m = make_manager(clock)
            pid = m.person_add("An")
            m._pending = {"person_id": pid, "expires": clock.now + ENROLL_PENDING_SECONDS}
            m._on_enrolled_event(Event({"finger_id": 11}))
            self.assertEqual(m.records[-1]["kind"], KIND_ENROLLED)
            self.assertEqual(m.records[-1]["finger_id"], 11)
            self.assertIn(11, m.people[pid]["ids"])
            self.assertEqual([e[0] for e in hass.bus.fired], [])

    def test_invalid_fid_no_record_no_assign_no_scan(self):
        clock = FakeClock()
        with mock.patch.object(mgr, "time", clock):
            hass, m = make_manager(clock)
            pid = m.person_add("An")
            m._pending = {"person_id": pid, "expires": clock.now + ENROLL_PENDING_SECONDS}
            m._on_enrolled_event(Event({"finger_id": 0}))
            m._on_enrolled_event(Event({"finger_id": "bad"}))
            self.assertEqual(m.records, [])
            self.assertEqual(m.people[pid]["ids"], [])
            self.assertEqual(hass.bus.fired, [])
            self.assertIsNotNone(m._pending)

    def test_failure_status_creates_nothing(self):
        # Genuine firmware failure string (tzm1026.cpp command_failed_ during
        # enroll) must not produce enrolled records, assignments or scans.
        # Current behavior also leaves a live pending untouched.
        clock = FakeClock()
        with mock.patch.object(mgr, "time", clock):
            hass, m = make_manager(clock, entities={"last_id": "sensor.last"})
            pid = m.person_add("An")
            m._pending = {"person_id": pid, "expires": clock.now + ENROLL_PENDING_SECONDS}
            hass.states.set("sensor.last", "9")
            m._on_status_change(Event({
                "new_state": FakeHAMState("enroll_failed_wait_lift"),
                "old_state": FakeHAMState("ready"),
            }))
            self.assertEqual(m.records, [])
            self.assertEqual(m.people[pid]["ids"], [])
            self.assertEqual(hass.bus.fired, [])
            self.assertIsNotNone(m._pending)

    def test_no_pending_records_without_assign(self):
        clock = FakeClock()
        with mock.patch.object(mgr, "time", clock):
            _, m = make_manager(clock)
            pid = m.person_add("An")
            m._on_enrolled_event(Event({"finger_id": 13}))
            self.assertEqual(m.records[-1]["kind"], KIND_ENROLLED)
            self.assertEqual(m.records[-1]["finger_id"], 13)
            self.assertEqual(m.people[pid]["ids"], [])

    def test_event_plus_status_double_fire_dedupes(self):
        # The designed dedupe case: bus event AND status fallback for the same
        # enrollment collapse into one record and one assignment.
        clock = FakeClock()
        with mock.patch.object(mgr, "time", clock):
            hass, m = make_manager(clock, entities={"last_id": "sensor.last"})
            pid = m.person_add("An")
            m._pending = {"person_id": pid, "expires": clock.now + ENROLL_PENDING_SECONDS}
            hass.states.set("sensor.last", "14")
            m._on_enrolled_event(Event({"finger_id": 14}))
            m._on_status_change(Event({
                "new_state": FakeHAMState("Đăng ký thành công"),
                "old_state": FakeHAMState("ready"),
            }))
            enrolled = [r for r in m.records if r["kind"] == KIND_ENROLLED]
            self.assertEqual(len(enrolled), 1)
            self.assertEqual(m.people[pid]["ids"], [14])

    def test_enrolled_refreshes_snapshot_and_signals(self):
        # Wave 5B decision: no scan event needed after enrollment. Freshness
        # comes from the synchronous model update plus SIGNAL_CHANGED (the
        # panel reloads via its WS subscription). Locks: snapshot reflects
        # the assignment, pending is cleared, dispatcher is signaled, and no
        # bus scan event is emitted on this path.
        clock = FakeClock()
        with mock.patch.object(mgr, "time", clock):
            hass, m = make_manager(clock)
            pid = m.person_add("An")
            m._pending = {"person_id": pid, "expires": clock.now + ENROLL_PENDING_SECONDS}
            DISPATCHED.clear()
            m._on_enrolled_event(Event({"finger_id": 21}))
            snap = m.snapshot()
            mine = [p for p in snap["people"] if p["id"] == pid][0]
            self.assertEqual(mine["ids"], [21])
            self.assertIsNone(snap["pending"])
            self.assertTrue(any(s == SIGNAL_CHANGED for s, _ in DISPATCHED))
            self.assertEqual([e[0] for e in hass.bus.fired], [])
            mine_records = [r for r in snap["records"] if r["finger_id"] == 21]
            self.assertEqual([r["kind"] for r in mine_records], [KIND_ENROLLED])


class FakeHAMState:
    def __init__(self, state):
        self.state = state


class StatusChangeTest(unittest.TestCase):
    def _ev(self, new, old="Sẵn sàng"):
        return Event({"new_state": FakeHAMState(new), "old_state": FakeHAMState(old)})

    def test_enroll_ok_uses_last_id(self):
        clock = FakeClock()
        with mock.patch.object(mgr, "time", clock):
            hass, m = make_manager(clock, entities={"last_id": "sensor.last"})
            hass.states.set("sensor.last", "12")
            m._on_status_change(self._ev("Đăng ký thành công"))
            self.assertEqual(m.records[-1], {**m.records[-1], "kind": KIND_ENROLLED, "finger_id": 12})

    def test_enroll_ok_without_last_id_ignored(self):
        _, m = make_manager(FakeClock(), entities={})
        m._on_status_change(self._ev("Đăng ký thành công"))
        self.assertEqual(m.records, [])

    def test_deleted_one_forgets_mapping(self):
        clock = FakeClock()
        with mock.patch.object(mgr, "time", clock):
            hass, m = make_manager(clock, entities={"last_id": "sensor.last"})
            pid = m.person_add("An", ids=[4])
            hass.states.set("sensor.last", "4")
            m._on_status_change(self._ev("Đã xóa vân tay"))
            self.assertNotIn(4, m.people[pid]["ids"])

    def test_deleted_all_forgets_everything(self):
        _, m = make_manager(FakeClock())
        m.person_add("An", ids=[4])
        m.person_add("Binh", ids=[5])
        m._on_status_change(self._ev("Đã xóa hết"))
        self.assertTrue(all(p["ids"] == [] for p in m.people.values()))

    def test_same_state_ignored(self):
        _, m = make_manager(FakeClock(), entities={"last_id": "sensor.last"})
        m._on_status_change(self._ev("Sẵn sàng", old="Sẵn sàng"))
        self.assertEqual(m.records, [])

    def test_unrelated_state_ignored(self):
        _, m = make_manager(FakeClock())
        m._on_status_change(self._ev("Đang nhận diện"))
        self.assertEqual(m.records, [])

    def test_unavailable_status_ignored(self):
        # HA marks a disconnected sensor unavailable/unknown; neither is a
        # firmware action string and neither must create history.
        _, m = make_manager(FakeClock(), entities={"last_id": "sensor.last"})
        m._on_status_change(self._ev("unavailable"))
        m._on_status_change(self._ev("unknown"))
        self.assertEqual(m.records, [])

    def test_unavailable_last_id_is_not_used(self):
        # A "enroll succeeded" status with an unavailable last_id sensor must
        # not turn the literal state into a finger ID or create a record.
        clock = FakeClock()
        with mock.patch.object(mgr, "time", clock):
            hass, m = make_manager(clock, entities={"last_id": "sensor.last"})
            hass.states.set("sensor.last", "unavailable")
            m._on_status_change(self._ev("Đăng ký thành công"))
            self.assertEqual(m.records, [])

    def test_status_race_documents_current_behavior(self):
        # Simulates firmware updating status BEFORE last_id: the manager reads
        # whatever last_id currently holds. HARDWARE TEST REQUIRED to decide
        # whether a deferred re-read is needed; this locks the behavior.
        clock = FakeClock()
        with mock.patch.object(mgr, "time", clock):
            hass, m = make_manager(clock, entities={"last_id": "sensor.last"})
            hass.states.set("sensor.last", "3")  # stale: real new id is 8
            m._on_status_change(self._ev("Đăng ký thành công"))
            self.assertEqual(m.records[-1]["finger_id"], 3)


class PeopleTest(unittest.TestCase):
    def test_add_rename_delete(self):
        _, m = make_manager(FakeClock())
        pid = m.person_add("  An  ")
        self.assertEqual(m.people[pid]["name"], "An")
        m.person_rename(pid, "Binh")
        self.assertEqual(m.people[pid]["name"], "Binh")
        m.person_delete(pid)
        self.assertNotIn(pid, m.people)

    def test_name_validation(self):
        _, m = make_manager(FakeClock())
        with self.assertRaises(ManagerError):
            m.person_add("   ")
        with self.assertRaises(ManagerError):
            m.person_add("x" * 61)
        m.person_add("An")
        with self.assertRaises(ManagerError):
            m.person_add("an")  # casefold duplicate
        with self.assertRaises(ManagerError):
            m.person_rename("nope", "X")
        with self.assertRaises(ManagerError):
            m.id_assign(0, None)
        with self.assertRaises(ManagerError):
            m.id_assign("abc", None)

    def test_id_assign_moves_between_people(self):
        _, m = make_manager(FakeClock())
        a = m.person_add("An", ids=[7])
        b = m.person_add("Binh")
        m.id_assign(7, b)
        self.assertNotIn(7, m.people[a]["ids"])
        self.assertIn(7, m.people[b]["ids"])
        m.id_assign(7, None)
        self.assertNotIn(7, m.people[b]["ids"])

    def test_delete_clears_pending(self):
        _, m = make_manager(FakeClock())
        pid = m.person_add("An")
        m._pending = {"person_id": pid, "expires": 999}
        m.person_delete(pid)
        self.assertIsNone(m._pending)


class PruneTest(unittest.TestCase):
    def test_retention_and_max(self):
        clock = FakeClock(now=1_700_000_000.0)
        with mock.patch.object(mgr, "time", clock):
            _, m = make_manager(clock, retention_days=7, max_records=3)
            old_ms = int((clock.now - 8 * 86400) * 1000)
            m.records = [
                {"ts": old_ms, "kind": KIND_MATCH, "finger_id": 1},
                {"ts": int(clock.now * 1000) - 3000, "kind": KIND_MATCH, "finger_id": 2},
                {"ts": int(clock.now * 1000) - 2000, "kind": KIND_MATCH, "finger_id": 3},
                {"ts": int(clock.now * 1000) - 1000, "kind": KIND_MATCH, "finger_id": 4},
                {"ts": int(clock.now * 1000), "kind": KIND_MATCH, "finger_id": 5},
            ]
            m._prune()
            self.assertEqual([r["finger_id"] for r in m.records], [3, 4, 5])

    def test_records_clear(self):
        _, m = make_manager(FakeClock())
        m.records.append({"ts": 1, "kind": KIND_MATCH, "finger_id": 1})
        m.records_clear()
        self.assertEqual(m.records, [])


class SnapshotTest(unittest.TestCase):
    def test_structure_and_stats(self):
        clock = FakeClock()
        with mock.patch.object(mgr, "time", clock):
            _, m = make_manager(clock)
            pid = m.person_add("An", ids=[7])
            m._on_matched(Event({"finger_id": 7}))
            m._on_no_match(Event({}))
            snap = m.snapshot()
            self.assertEqual(set(snap), {"people", "unmapped", "records", "stats", "pending", "settings"})
            self.assertEqual(snap["people"][0]["id"], pid)
            self.assertEqual(snap["people"][0]["count"], 1)
            self.assertEqual(snap["unmapped"], [])
            self.assertEqual(snap["stats"]["match_24h"], 1)
            self.assertEqual(snap["stats"]["no_match_24h"], 1)
            self.assertIsNone(snap["pending"])

    def test_pending_expiry_cleared(self):
        clock = FakeClock()
        with mock.patch.object(mgr, "time", clock):
            _, m = make_manager(clock)
            pid = m.person_add("An")
            m._pending = {"person_id": pid, "expires": clock.now - 5}
            snap = m.snapshot()
            self.assertIsNone(snap["pending"])
            self.assertIsNone(m._pending)


class WatchEntitiesTest(unittest.TestCase):
    def test_tracks_status_only_when_present(self):
        TRACKED.clear()
        _, m = make_manager(FakeClock(), entities={"status": "sensor.st", "count": "sensor.c"})
        m.watch_entities({"status": "sensor.st", "count": "sensor.c"})
        self.assertEqual(TRACKED, [(["sensor.st"], m._on_status_change)])
        TRACKED.clear()
        m.watch_entities({"count": "sensor.c"})
        self.assertEqual(TRACKED, [])


class EnrollServiceTest(unittest.IsolatedAsyncioTestCase):
    async def test_start_sets_pending_and_presses(self):
        _, m = make_manager(FakeClock(), entities={"enroll": "button.en", "cancel": "button.cx"})
        pid = m.person_add("An")
        await m.async_enroll_start(pid)
        self.assertIsNotNone(m._pending)
        self.assertEqual(m._pending["person_id"], pid)
        self.assertEqual(m.hass.services.calls[-1][:3], ("button", "press", {"entity_id": "button.en"}))

    async def test_start_missing_button(self):
        _, m = make_manager(FakeClock(), entities={})
        pid = m.person_add("An")
        with self.assertRaises(ManagerError):
            await m.async_enroll_start(pid)

    async def test_start_unknown_person(self):
        _, m = make_manager(FakeClock(), entities={"enroll": "button.en"})
        with self.assertRaises(ManagerError):
            await m.async_enroll_start("nope")

    async def test_cancel_clears_and_presses(self):
        _, m = make_manager(FakeClock(), entities={"cancel": "button.cx"})
        m._pending = {"person_id": "x", "expires": 999}
        await m.async_enroll_cancel()
        self.assertIsNone(m._pending)
        self.assertEqual(m.hass.services.calls[-1][:3], ("button", "press", {"entity_id": "button.cx"}))

    async def test_cancel_without_button_entity(self):
        _, m = make_manager(FakeClock(), entities={})
        m._pending = {"person_id": "x", "expires": 999}
        await m.async_enroll_cancel()  # must not raise
        self.assertIsNone(m._pending)
        self.assertEqual(m.hass.services.calls, [])

    async def test_load_store(self):
        _, m = make_manager(FakeClock())
        await m.async_load()
        self.assertEqual((m.people, m.records), ({}, []))


if __name__ == "__main__":
    unittest.main()
