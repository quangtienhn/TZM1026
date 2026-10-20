"""WebSocket API used by the sidebar panel."""
from __future__ import annotations

from collections.abc import Callable
from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from .const import (
    CONF_DEVICE_ID,
    CONF_MAX_RECORDS,
    CONF_REQUIRE_ADMIN,
    CONF_RETENTION_DAYS,
    CONF_SHOW_IN_SIDEBAR,
    CONF_SIDEBAR_TITLE,
    DEFAULT_MAX_RECORDS,
    DEFAULT_RETENTION_DAYS,
    DEFAULT_SIDEBAR_TITLE,
    DOMAIN,
    SETTINGS_KEYS,
    SIDEBAR_TITLE_MAX_LEN,
    SIGNAL_CHANGED,
    WS_GET_CONFIG,
    collapse_spaces,
)
from .entities import detect_entities, device_title, esphome_candidates, is_valid_device
from .manager import ManagerError, TZM1026Manager


def _manager(hass: HomeAssistant) -> TZM1026Manager | None:
    return hass.data.get(DOMAIN, {}).get("manager")


def _opts(hass: HomeAssistant) -> dict[str, Any]:
    entries = hass.config_entries.async_entries(DOMAIN)
    return {**entries[0].data, **entries[0].options} if entries else {}


# Settings keys accepted by ws_set_settings. Single source of truth lives in
# const.SETTINGS_KEYS (also asserted by tests); keep this alias for readability.
_SETTINGS_KEYS = SETTINGS_KEYS


@callback
def async_register(hass: HomeAssistant) -> None:
    for cmd in (ws_get_config, ws_get_data, ws_subscribe, ws_person_add, ws_person_rename, ws_person_delete,
                ws_id_assign, ws_enroll_start, ws_enroll_cancel, ws_records_clear, ws_get_settings, ws_set_settings):
        websocket_api.async_register_command(hass, cmd)


@websocket_api.websocket_command({vol.Required("type"): WS_GET_CONFIG})
@callback
def ws_get_config(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Tell the panel which entity_id plays which role."""
    # NOTE: intentionally without @require_admin. The panel (including
    # require_admin=False mode) needs this entity map to render for every
    # user allowed to open it. The response carries only already-public
    # metadata (device_id, device name, entity_ids) — no people/history data,
    # which stay behind the admin-gated commands below.
    opts = _opts(hass)
    device_id = opts.get(CONF_DEVICE_ID)
    if not device_id:
        connection.send_error(msg["id"], "not_configured", "TZM1026 Manager is not configured")
        return
    connection.send_result(msg["id"], {
        "device_id": device_id,
        "device_name": device_title(hass, device_id),
        "entities": detect_entities(hass, device_id),
    })


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/get_data"})
@websocket_api.require_admin
@callback
def ws_get_data(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    mgr = _manager(hass)
    if mgr is None:
        connection.send_error(msg["id"], "not_configured", "TZM1026 Manager is not configured")
        return
    connection.send_result(msg["id"], mgr.snapshot())


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/subscribe"})
@websocket_api.require_admin
@callback
def ws_subscribe(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Push a 'changed' ping so the panel re-fetches (live enroll / scan updates)."""

    @callback
    def forward() -> None:
        connection.send_message(websocket_api.event_message(msg["id"], {"changed": True}))

    connection.subscriptions[msg["id"]] = async_dispatcher_connect(hass, SIGNAL_CHANGED, forward)
    connection.send_result(msg["id"])


def _guarded(fn: Callable[[TZM1026Manager, dict[str, Any]], Any]):
    """Run a manager mutation, converting ManagerError into a WS error the panel can toast."""

    async def handler(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
        mgr = _manager(hass)
        if mgr is None:
            connection.send_error(msg["id"], "not_configured", "TZM1026 Manager is not configured")
            return
        try:
            result = fn(mgr, msg)
            if hasattr(result, "__await__"):
                result = await result
        except ManagerError as err:
            connection.send_error(msg["id"], "invalid", str(err))
            return
        connection.send_result(msg["id"], result)

    return handler


_PERSON = vol.Required("person_id")


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/person_add", vol.Required("name"): str,
                                   vol.Optional("ids"): [vol.Any(int, str)]})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_person_add(hass, connection, msg):
    await _guarded(lambda m, d: {"person_id": m.person_add(d["name"], d.get("ids"))})(hass, connection, msg)


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/person_rename", _PERSON: str, vol.Required("name"): str})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_person_rename(hass, connection, msg):
    await _guarded(lambda m, d: m.person_rename(d["person_id"], d["name"]))(hass, connection, msg)


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/person_delete", _PERSON: str})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_person_delete(hass, connection, msg):
    await _guarded(lambda m, d: m.person_delete(d["person_id"]))(hass, connection, msg)


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/id_assign", vol.Required("finger_id"): vol.Any(int, str),
                                   vol.Required("person_id"): vol.Any(str, None)})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_id_assign(hass, connection, msg):
    await _guarded(lambda m, d: m.id_assign(d["finger_id"], d["person_id"]))(hass, connection, msg)


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/enroll_start", _PERSON: str})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_enroll_start(hass, connection, msg):
    await _guarded(lambda m, d: m.async_enroll_start(d["person_id"]))(hass, connection, msg)


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/enroll_cancel"})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_enroll_cancel(hass, connection, msg):
    await _guarded(lambda m, d: m.async_enroll_cancel())(hass, connection, msg)


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/records_clear"})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_records_clear(hass, connection, msg):
    await _guarded(lambda m, d: m.records_clear())(hass, connection, msg)


def _settings_payload(hass: HomeAssistant) -> dict[str, Any]:
    o = _opts(hass)
    return {
        CONF_SHOW_IN_SIDEBAR: bool(o.get(CONF_SHOW_IN_SIDEBAR, True)),
        CONF_SIDEBAR_TITLE: o.get(CONF_SIDEBAR_TITLE) or DEFAULT_SIDEBAR_TITLE,
        CONF_REQUIRE_ADMIN: bool(o.get(CONF_REQUIRE_ADMIN, True)),
        CONF_RETENTION_DAYS: int(o.get(CONF_RETENTION_DAYS, DEFAULT_RETENTION_DAYS)),
        CONF_MAX_RECORDS: int(o.get(CONF_MAX_RECORDS, DEFAULT_MAX_RECORDS)),
        CONF_DEVICE_ID: o.get(CONF_DEVICE_ID),
        "devices": esphome_candidates(hass),
    }


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/get_settings"})
@websocket_api.require_admin
@callback
def ws_get_settings(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    if not hass.config_entries.async_entries(DOMAIN):
        connection.send_error(msg["id"], "not_configured", "TZM1026 Manager is not configured")
        return
    connection.send_result(msg["id"], _settings_payload(hass))


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/set_settings",
    vol.Optional(CONF_SHOW_IN_SIDEBAR): bool,
    vol.Optional(CONF_SIDEBAR_TITLE): str,
    vol.Optional(CONF_REQUIRE_ADMIN): bool,
    vol.Optional(CONF_RETENTION_DAYS): vol.All(int, vol.Range(min=1, max=3650)),
    vol.Optional(CONF_MAX_RECORDS): vol.All(int, vol.Range(min=100, max=5000)),
    vol.Optional(CONF_DEVICE_ID): str,
})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_set_settings(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    entries = hass.config_entries.async_entries(DOMAIN)
    if not entries:
        connection.send_error(msg["id"], "not_configured", "TZM1026 Manager is not configured")
        return
    entry = entries[0]
    # Explicit allowlist: only known settings keys reach the config entry.
    # Unknown keys are rejected (not silently dropped) via the standard
    # WS error path, same as the validation errors below. Type/range limits
    # stay enforced by the voluptuous schema above.
    unknown = sorted(k for k in msg if k not in ("id", "type") and k not in _SETTINGS_KEYS)
    if unknown:
        connection.send_error(msg["id"], "invalid", f"Thiết lập không hợp lệ: {', '.join(unknown)}")
        return
    changes = {k: v for k, v in msg.items() if k in _SETTINGS_KEYS}
    if CONF_SIDEBAR_TITLE in changes:
        title = collapse_spaces(changes[CONF_SIDEBAR_TITLE])
        if not title or len(title) > SIDEBAR_TITLE_MAX_LEN:
            connection.send_error(msg["id"], "invalid", "Tên trên sidebar phải có 1–30 ký tự")
            return
        changes[CONF_SIDEBAR_TITLE] = title
    if CONF_DEVICE_ID in changes and not is_valid_device(hass, changes[CONF_DEVICE_ID]):
        connection.send_error(msg["id"], "invalid", "Thiết bị này không có entity TZM1026")
        return
    hass.config_entries.async_update_entry(entry, options={**entry.options, **changes})
    await hass.async_block_till_done()
    connection.send_result(msg["id"], _settings_payload(hass))
