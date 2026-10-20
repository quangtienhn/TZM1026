"""TZM1026 Fingerprint Manager - sidebar panel for the ESPHome TZM1026 device."""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from homeassistant.components import frontend, panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback

from .const import (
    CONF_DEVICE_ID,
    CONF_MAX_RECORDS,
    CONF_REQUIRE_ADMIN,
    CONF_RETENTION_DAYS,
    CONF_SHOW_IN_SIDEBAR,
    CONF_SIDEBAR_TITLE,
    DEFAULT_MAX_RECORDS,
    DEFAULT_RETENTION_DAYS,
    DEFAULT_SIDEBAR_ICON,
    DEFAULT_SIDEBAR_TITLE,
    DOMAIN,
    PANEL_ELEMENT,
    PANEL_JS,
    PANEL_URL_PATH,
    STATIC_URL,
    VERSION,
)
from . import websocket as tzm_ws
from .entities import REQUIRED_ROLES, detect_entities
from .manager import TZM1026Manager

_LOGGER = logging.getLogger(__name__)

_FLAG_STATIC = "static_registered"
_FLAG_WS = "ws_registered"


def entry_options(entry: ConfigEntry) -> dict[str, Any]:
    """Merge data and options (options win)."""
    return {**entry.data, **entry.options}


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    store = hass.data.setdefault(DOMAIN, {})

    # Static files / websocket command can only be registered once per HA run.
    if not store.get(_FLAG_STATIC):
        await hass.http.async_register_static_paths(
            [StaticPathConfig(STATIC_URL, str(Path(__file__).parent / "frontend"), False)]
        )
        store[_FLAG_STATIC] = True
    if not store.get(_FLAG_WS):
        tzm_ws.async_register(hass)
        store[_FLAG_WS] = True

    opts = entry_options(entry)
    entities = detect_entities(hass, opts[CONF_DEVICE_ID])
    missing = [role for role in REQUIRED_ROLES if role not in entities]
    if missing:
        # Warn once at setup; never fail setup and never touch mapping or
        # fallbacks. The panel marks missing roles in the UI instead.
        _LOGGER.warning(
            "TZM1026 Manager: device %s is missing required entities for roles: %s. "
            "Enroll/delete/confirm actions may not work until the ESPHome YAML provides them.",
            opts[CONF_DEVICE_ID],
            ", ".join(missing),
        )
    manager = TZM1026Manager(
        hass,
        opts[CONF_DEVICE_ID],
        entities,
        retention_days=int(opts.get(CONF_RETENTION_DAYS, DEFAULT_RETENTION_DAYS)),
        max_records=int(opts.get(CONF_MAX_RECORDS, DEFAULT_MAX_RECORDS)),
    )
    await manager.async_load()
    manager.async_start()
    store["manager"] = manager
    store["device_id"] = opts[CONF_DEVICE_ID]

    await _async_register_panel(hass, entry)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    manager = hass.data.get(DOMAIN, {}).pop("manager", None)
    if manager is not None:
        await manager.async_stop()
    frontend.async_remove_panel(hass, PANEL_URL_PATH, warn_if_unknown=False)
    return True


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Options changed. Reload only when the device changed; otherwise apply live
    (retention/limits to the manager, sidebar entry only if its settings changed)."""
    store = hass.data.get(DOMAIN, {})
    opts = entry_options(entry)
    if opts.get(CONF_DEVICE_ID) != store.get("device_id"):
        await hass.config_entries.async_reload(entry.entry_id)
        return
    manager = store.get("manager")
    if manager is not None:
        manager.update_settings(
            int(opts.get(CONF_RETENTION_DAYS, DEFAULT_RETENTION_DAYS)),
            int(opts.get(CONF_MAX_RECORDS, DEFAULT_MAX_RECORDS)),
        )
    if _sidebar_key(opts) != store.get("sidebar"):
        frontend.async_remove_panel(hass, PANEL_URL_PATH, warn_if_unknown=False)
        await _async_register_panel(hass, entry)


def _sidebar_key(opts: dict[str, Any]) -> tuple:
    return (
        bool(opts.get(CONF_SHOW_IN_SIDEBAR, True)),
        (opts.get(CONF_SIDEBAR_TITLE) or DEFAULT_SIDEBAR_TITLE).strip(),
        bool(opts.get(CONF_REQUIRE_ADMIN, True)),
    )


async def _async_register_panel(hass: HomeAssistant, entry: ConfigEntry) -> None:
    opts = entry_options(entry)
    hass.data.setdefault(DOMAIN, {})["sidebar"] = _sidebar_key(opts)
    show = opts.get(CONF_SHOW_IN_SIDEBAR, True)
    title = (opts.get(CONF_SIDEBAR_TITLE) or DEFAULT_SIDEBAR_TITLE).strip()

    # Panel is ALWAYS registered (reachable at /tzm1026-manager). Hiding it from
    # the sidebar == registering it without sidebar_title / sidebar_icon.
    await panel_custom.async_register_panel(
        hass,
        frontend_url_path=PANEL_URL_PATH,
        webcomponent_name=PANEL_ELEMENT,
        sidebar_title=title if show else None,
        sidebar_icon=DEFAULT_SIDEBAR_ICON if show else None,
        module_url=f"{STATIC_URL}/{PANEL_JS}?v={VERSION}",
        embed_iframe=False,
        require_admin=opts.get(CONF_REQUIRE_ADMIN, True),
    )
