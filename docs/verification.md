# Verification status

This document describes what is actually verified for the source in this
repository. It does not upgrade user reports to independent observations.

## Automated checks

- Offline unit tests: **62 / 62 pass**
  - Command: `python -B -m unittest discover -s tests -t .`
  - Environment: Python standard library only; no Home Assistant, ESPHome,
    hardware, or network.
  - Coverage includes manager event handling, enrollment record/assign,
    invalid-ID rejection, pending expiry, 10-second event/status dedupe,
    post-enrollment snapshot refresh without a scan event, settings allowlist,
    and packaging/manifest guards.
- JSON structure of `hacs.json`, `manifest.json`, and translations is checked
  during repository preparation.
- No plaintext production password was found in the repository; the reference
  YAML uses `!secret` references only.

## Not run

- **ESPHome 2026.9.1 compile:** not run. The preparation environment has no
  `esphome` module, PlatformIO/compiler toolchain, or Docker. A passing unit
  test is not compile evidence.
- **ESPHome YAML schema validation:** not run. Only static YAML structure and
  indentation were inspected.
- **HACS / hassfest / HACS validation:** not run.
- **Home Assistant runtime:** no HA instance was started or modified.

## User-reported hardware result (Wave 5C)

The user reports flashing the Wave 5C production configuration and confirming:

- enrollment event reaches the manager;
- HAOS records the enrollment and assigns the finger to the pending person;
- the panel refreshes after enrollment;
- no duplicate record is created when the event and status-text fallback both
  fire.

This is **user-confirmed**, not independently observed here. No build log,
event trace, or runtime capture was supplied.

## Still unverified independently

- Reproducible ESPHome compile from this repository layout.
- `data_template` rendering and event-vs-status timing on the device.
- HA config/options flows, WebSocket round-trips, panel static serving,
  hassfest/HACS validation.
- `status`/`error` entity-domain mapping (needs an entity-registry probe).
- Lockout end-to-end: the shipped firmware has no lockout logic, and the
  integration's `fingerprint_lockout` event has no known producer.
- Multi-device event crosstalk and status-before-`last_id` ordering.
- HACS installation from a private repository: HACS documentation states that
  only public GitHub repositories work with HACS. A public test copy or another
  distribution method will be needed for HACS installation testing.
- HACS brand asset: no `brand/icon.png` is provided yet; HACS publish
  requirements expect one.

## Known edge case (not changed)

The firmware calls `trigger_enroll_success_(response.user_id)` in
`ENROLL_STEP_3` without a `user_id != 0` guard. The match path has that guard
(`esphome/components/tzm1026/tzm1026.cpp:517`); the enroll path does not. If a
success ACK ever carried ID 0, the YAML would emit `finger_id: '0'`; the
manager rejects 0, so no record or assignment occurs. Failure, cancel, and
retry cannot reach the trigger because it only runs on the ACK-success branch.

No change was made: it would alter the hardware-verified production
configuration and has not been observed on hardware.

## Provenance and licensing

- No author, copyright, or license headers were found in the source.
- `manifest.json` previously used placeholder `github.com/local` URLs;
  this repository updates only `documentation`, `issue_tracker`, and
  `codeowners` to the real target. The integration domain and version
  (`tzm1026_manager`, `1.2.0`) are unchanged.
- No LICENSE file is included. Redistribution rights are unresolved. Resolve
  provenance and licensing before making the repository public or
  distributing firmware/binaries.

## Repository preparation changes

- Added HACS layout: `custom_components/tzm1026_manager/`, `hacs.json`,
  root `README.md`, `.gitignore`.
- Kept the ESPHome component and examples under `esphome/`, separate from the
  integration.
- Included a sanitized reference YAML; the production YAML with local secrets
  is not included.
- Adapted test loader paths and documentation links to the repository layout.
- No integration business logic, UART protocol, entity IDs, storage schema, or
  version was changed.
