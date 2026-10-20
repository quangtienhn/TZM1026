"""Map the entities of the ESPHome TZM1026 device to panel roles.

Matching is done on the *original* entity name that ESPHome registers (the
``name:`` in the YAML), so it keeps working when the user renames entity_ids
or friendly names in Home Assistant. entity_id suffix is used as a fallback.
"""
from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.util import slugify

# role -> (domain, name exactly as declared in the ESPHome YAML)
ENTITY_MAP: dict[str, tuple[str, str]] = {
    # binary_sensor
    "touch": ("binary_sensor", "TM1026 Finger Touch"),
    "ready": ("binary_sensor", "TM1026 Ready"),
    "lockout": ("binary_sensor", "TM1026 Lockout Active"),
    # sensor
    "count": ("sensor", "TM1026 Fingerprint Count"),
    "last_id": ("sensor", "TM1026 Last Finger ID"),
    "unused_id": ("sensor", "TM1026 Next Unused ID"),
    # text_sensor
    "status": ("sensor", "TM1026 Status"),
    "error": ("sensor", "TM1026 Error"),
    # number
    "enroll_id": ("number", "TM1026 Enroll ID"),
    "enroll_role": ("number", "TM1026 Enroll Role"),
    "delete_id": ("number", "TM1026 Delete ID"),
    "delete_role": ("number", "TM1026 Delete Role"),
    "match_role": ("number", "TM1026 Match Role"),
    "lock_threshold": ("number", "TM1026 No-Match Threshold"),
    "lock_window": ("number", "TM1026 No-Match Window (s)"),
    "lock_duration": ("number", "TM1026 Lockout Duration (s)"),
    # button
    "enroll": ("button", "TM1026 Enroll"),
    "match": ("button", "TM1026 Match"),
    "cancel": ("button", "TM1026 Cancel"),
    "delete": ("button", "TM1026 Delete Fingerprint"),
    "delete_all": ("button", "TM1026 Delete ALL"),
    "refresh": ("button", "TM1026 Refresh Count"),
    "get_unused": ("button", "TM1026 Get Unused ID"),
    "confirm_delete": ("button", "TM1026 Confirm Delete"),
    # switch
    "auto_match": ("switch", "TM1026 Auto Match"),
}

# Roles without which the panel is useless -> used to validate the chosen device.
REQUIRED_ROLES = ("enroll", "delete", "confirm_delete")


def _norm(text: str | None) -> str:
    return " ".join((text or "").casefold().split())


def detect_entities(hass: HomeAssistant, device_id: str) -> dict[str, str]:
    """Return {role: entity_id} for every role found on the given device."""
    ent_reg = er.async_get(hass)
    entries = er.async_entries_for_device(ent_reg, device_id)
    result: dict[str, str] = {}
    used: set[str] = set()

    for role, (domain, name) in ENTITY_MAP.items():
        want = _norm(name)
        want_slug = slugify(name)
        candidates = [e for e in entries if e.domain == domain and e.entity_id not in used]

        match = next(
            (e for e in candidates if want in (_norm(e.original_name), _norm(e.name))),
            None,
        )
        if match is None:
            match = next(
                (
                    e
                    for e in candidates
                    if e.entity_id.split(".", 1)[1].endswith(want_slug)
                ),
                None,
            )
        if match is not None:
            result[role] = match.entity_id
            used.add(match.entity_id)
    return result


def device_title(hass: HomeAssistant, device_id: str) -> str | None:
    device = dr.async_get(hass).async_get(device_id)
    if device is None:
        return None
    return device.name_by_user or device.name


def is_valid_device(hass: HomeAssistant, device_id: str) -> bool:
    found = detect_entities(hass, device_id)
    return all(role in found for role in REQUIRED_ROLES)


def esphome_candidates(hass: HomeAssistant) -> list[dict[str, str]]:
    """ESPHome devices that look like a TZM1026 (for the device picker in the panel settings)."""
    out = []
    for dev in dr.async_get(hass).devices.values():
        is_esphome = any(
            (e := hass.config_entries.async_get_entry(cid)) is not None and e.domain == "esphome"
            for cid in dev.config_entries
        )
        if is_esphome and is_valid_device(hass, dev.id):
            out.append({"id": dev.id, "name": dev.name_by_user or dev.name or dev.id})
    return sorted(out, key=lambda d: d["name"].casefold())
