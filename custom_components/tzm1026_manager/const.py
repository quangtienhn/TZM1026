"""Constants for the TZM1026 Fingerprint Manager panel."""
from __future__ import annotations

DOMAIN = "tzm1026_manager"
VERSION = "1.2.0"

CONF_DEVICE_ID = "device_id"
CONF_SHOW_IN_SIDEBAR = "show_in_sidebar"
CONF_SIDEBAR_TITLE = "sidebar_title"
CONF_REQUIRE_ADMIN = "require_admin"

DEFAULT_SIDEBAR_TITLE = "Vân Tay"
DEFAULT_SIDEBAR_ICON = "mdi:fingerprint"

PANEL_URL_PATH = "tzm1026-manager"
PANEL_ELEMENT = "tzm1026-manager-panel"
PANEL_JS = "tzm1026-panel.js"
STATIC_URL = "/tzm1026_manager_static"

WS_GET_CONFIG = f"{DOMAIN}/get_config"

CONF_RETENTION_DAYS = "retention_days"
CONF_MAX_RECORDS = "max_records"
DEFAULT_RETENTION_DAYS = 90
DEFAULT_MAX_RECORDS = 1000

# Sidebar title rule shared by OptionsFlow and ws_set_settings: collapse runs
# of whitespace, reject empty, cap length. Both writers must store only titles
# satisfying this rule.
SIDEBAR_TITLE_MAX_LEN = 30


def collapse_spaces(value) -> str:
    """Collapse all whitespace runs to single spaces and strip the ends."""
    return " ".join(str(value).split())


def normalize_sidebar_title(value, default=DEFAULT_SIDEBAR_TITLE, max_len=SIDEBAR_TITLE_MAX_LEN) -> str:
    """Normalize a sidebar title the same way on every config path.

    Empty-after-collapse falls back to the default and overlong titles are
    capped, so the stored value always satisfies the rule. The WebSocket path
    rejects instead of sanitizing (it has its own error message); both share
    the collapsing behavior through collapse_spaces().
    """
    title = collapse_spaces(value)
    if not title:
        return default
    return title[:max_len]


# Settings keys accepted by ws_set_settings. Single source of truth, also
# asserted by tests. Must stay in sync with the voluptuous schema on
# ws_set_settings and the OptionsFlow fields.
SETTINGS_KEYS = (
    CONF_SHOW_IN_SIDEBAR,
    CONF_SIDEBAR_TITLE,
    CONF_REQUIRE_ADMIN,
    CONF_RETENTION_DAYS,
    CONF_MAX_RECORDS,
    CONF_DEVICE_ID,
)

STORAGE_KEY = DOMAIN
STORAGE_VERSION = 1

# HA bus events
EVENT_FP_MATCHED = "esphome.fingerprint_matched"
EVENT_FP_NO_MATCH = "esphome.fingerprint_no_match"
EVENT_FP_LOCKOUT = "esphome.fingerprint_lockout"
EVENT_FP_ENROLLED = "esphome.fingerprint_enrolled"  # optional, see README
EVENT_SCAN = f"{DOMAIN}_scan"  # fired by this integration with the resolved name

SIGNAL_CHANGED = f"{DOMAIN}_changed"

# record kinds
KIND_MATCH = "match"
KIND_NO_MATCH = "no_match"
KIND_LOCKOUT = "lockout"
KIND_ENROLLED = "enrolled"

ENROLL_PENDING_SECONDS = 120
