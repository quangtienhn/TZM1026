# TZM1026 history event contract (verified from source, Wave 3A)

This documents the Home Assistant event-bus contract that `tzm1026_manager`
consumes. Everything below is traced to shipped source; items that still need
a Home Assistant / hardware runtime check are marked **[UNVERIFIED]**.

## Consumer (verified: `custom_components/tzm1026_manager/manager.py`)

| Bus event | Payload fields used | Effect |
|---|---|---|
| `esphome.fingerprint_matched` | `finger_id` (required), `device_id` (optional) | History record `match` + `tzm1026_manager_scan` bus event with resolved person name |
| `esphome.fingerprint_no_match` | none (`device_id` optional, same rule) | History record `no_match` + scan event |
| `esphome.fingerprint_lockout` | none | History record `lockout` + scan event. **No known producer** (see below) |
| `esphome.fingerprint_enrolled` | `finger_id` (required) | History record `enrolled`; auto-assigns the ID to a pending person (see `ENROLL_PENDING_SECONDS`) |

Source: `manager.py` `_on_matched` / `_on_no_match` / `_on_lockout` /
`_on_enrolled_event` / `_handle_enrolled`.

## Payload rules (verified: `manager.py`)

- `finger_id`: accepted when it converts to int in **1–65535** (`_to_id`;
  ints, floats and numeric strings accepted, anything else ignored).
- `device_id`: optional. When present it must equal the managed ESPHome
  device ID or the event is ignored (`_is_ours`). When absent the event is
  accepted — fine for a single reader, ambiguous with several readers.
- Other fields are ignored.

## Status-text fallback (verified: `custom_components/tzm1026_manager/manager.py` + `esphome/components/tzm1026/tzm1026.cpp`)

When bus events are absent, the manager also watches the firmware status
text sensor:

| Status text | Needs | Effect |
|---|---|---|
| `Đăng ký thành công` | `last_id` sensor readable | Same as enrolled event |
| `Đã xóa vân tay` | `last_id` sensor readable | Drops the ID from person mappings |
| `Đã xóa hết` | — | Drops all ID mappings |

Source: `custom_components/tzm1026_manager/manager.py` `_on_status_change`,
`_last_id_from_sensor`; `esphome/components/tzm1026/tzm1026.cpp`
`publish_status_` calls. Caveat: match/no_match have **no**
status fallback — scan history needs the bus events above.

## Known gaps (verified, pending product decision)

- `fingerprint_lockout` has no producer: the shipped firmware contains no
  lockout logic (no `lockout` references in `esphome/components/tzm1026`)
  and no example wiring exists. The frontend lockout card therefore shows
  missing entities.
- The enroll-success trigger has no explicit `user_id != 0` guard (the match
  trigger does, `esphome/components/tzm1026/tzm1026.cpp:517`). If a success ACK carried ID 0, the YAML
  would emit `finger_id: '0'`; the manager rejects 0, so no record or
  assignment occurs. Failure/cancel/retry cannot reach the trigger. Not
  changed: it would alter the hardware-verified production configuration.
- `tzm1026_manager` creates **no entities itself**; it only maps ESPHome
  entities (`entities.py`). The `status`/`error` role mapping vs the
  firmware `text_sensor` platform still needs a Home Assistant runtime probe
  (entity-registry domain check) before any mapping change.

## Producer wiring

`esphome/examples/tzm1026-events.example.yaml` shows the ESPHome-side forwarding
(`on_match` / `on_no_match` / `on_enroll_success` → `homeassistant.event`).
The forwarding shape (`data_template` + `variables` + lambda `id`) is the
same one the production TZM1026-V1 device YAML uses, so the mechanism is
production-evidenced, not invented.

Wave 5C added the `on_enroll_success` block to the workspace copy of the
production device YAML. At the Wave 5 release the user reported flashing that
configuration and confirming: enrollment event recorded, assignment to the
pending person, panel refresh, and no duplicate record between the event and
the status-text fallback. This is a **user-reported hardware result**, not an
independent observation from this workspace; no build log or runtime capture
was supplied. Treat the example file as reference, not as a compiled/tested
artifact. Devices still running firmware without the block reach the manager
through the status-text fallback only.
