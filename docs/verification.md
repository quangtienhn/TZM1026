# Verification status

This document describes what is actually verified for the source in this
repository. It does not upgrade user reports to independent observations.

## Automated checks

- Offline unit tests: **75 / 75 pass**
  - Command: `python -B -m unittest discover -s tests -t .`
  - Environment: Python standard library only; no Home Assistant, ESPHome,
    hardware, or network.
  - Coverage includes manager event handling, enrollment record/assign,
    invalid-ID rejection, unavailable/unknown sensor states, fingerprint ID
    `0`, pending expiry, 10-second event/status dedupe, post-enrollment
    snapshot refresh without a scan event, settings allowlist, packaging
    guards, static ACK/timeout/match source contracts, and binary-STL case
    structure/topology.
  - The `test_protocol_contract.py` checks read C++ source text. They do not
    compile or execute the C++ component and are not hardware tests.
  - `test_case_assets.py` parses the STLs and checks mesh topology; it does
    not slice or print the case.
- Python AST parse: **PASS** (21 Python files).
- JSON parse: **PASS** (`hacs.json`, `manifest.json`, and translations).
- Manual HACS layout check: **PASS** for one integration directory, manifest
  keys, `hacs.json` name, and a valid PNG brand icon. This is not an official
  HACS or hassfest run.
- Tracked-file scan: no high-risk token pattern, archive, database, log, or
  production-YAML path was found. The reference YAML uses `!secret` references
  only.

## Case asset validation (2026-10-21)

Three owner-created STL files are included in `Case - TZM1026/`:
`Case.STL`, `Cover 1.STL`, and `Cover 2.STL`.

- Binary STL structure: **PASS**. Each 80-byte header is followed by a
  little-endian triangle count and 50-byte records; file sizes match the
  declared counts (1,408 / 780 / 844 triangles).
- Vertex bounds and finite values: **PASS**.
- Facet normals: **PASS** (all non-zero).
- Mesh topology: **PASS**. Vertex-welded edges occur exactly twice; no
  boundary or non-manifold edges and no degenerate triangles at 1e-6
  coordinate rounding.
- Editable CAD source: **NOT FOUND** in the repository, `D:\Workspace`, or the
  common user directories searched.
- Owner-reported physical validation: the owner confirms the three files are
  the owner's own design and reports successful 3D printing and successful
  assembly. This is owner-reported, not independently witnessed.
- Independent print/fit test by this repository: **NOT RUN**.
- No printer model, material, slicer, orientation, tolerance, or test-condition
  details were supplied.

The STL header text begins with `solid`, but the files are binary, not ASCII.
See `Case - TZM1026/README.md` for hashes, extents, file roles, and the
owner-confirmation statement. The owner-created STLs are included in the MIT
scope.

## ESPHome validation (2026.9.1)

ESPHome `2026.9.1` was installed in an isolated temporary virtual environment;
no Home Assistant environment was modified. The repository does not pin an
ESPHome revision, so `2026.9.1` is the sampled target, not a declared support
range.

- **Reference configuration:** `esphome config` **PASS**, using a temporary
  copy with an absolute `external_components` path and placeholder secrets.
- **Reference compile:** **PASS**. ESPHome 2026.9.1/ESP-IDF 5.5.5 produced
  `firmware.elf`, `firmware.ota.bin`, and `firmware.factory.bin` in a temporary
  build directory. Reported usage: RAM 33.0% (105,936 / 321,296 bytes); flash
  48.3% (887,200 / 1,835,008 bytes). The build log is local to the preparation
  environment and is not committed.
- **Basic example:** `esphome config` **PASS** after correcting the example's
  ESP32-C3 pins. The original example used GPIO17/GPIO16 for UART, which
  ESPHome rejects on the documented ESP32-C3 target; the example now uses
  GPIO5/GPIO4 for UART and GPIO3 for touch.
- **Basic example compile:** **PASS**. ESPHome 2026.9.1/ESP-IDF 5.5.5 produced
  `firmware.elf`, `firmware.ota.bin`, and `firmware.factory.bin` in a separate
  temporary build directory. Reported usage: RAM 32.1% (103,028 / 321,296
  bytes); flash 41.6% (764,240 / 1,835,008 bytes). The build log is local to
  the preparation environment and is not committed.
- **Reference warnings (not component failures):** ESPHome warns that the OTA
  password is redundant beside API encryption and that the WiFi AP has no
  `captive_portal` or `web_server`. These are reference-configuration
  warnings, retained rather than silently changing production-derived
  behavior.

## Manual provenance checks (2026-10-21)

- `ACK_*` name/value overlap with `dvb6666/esphome-components` documented. The
  exact 11 bare names/values match, declaration order differs, and no matching
  comments or substantial implementation expression were found. The longest
  exact token overlaps were generic C++ constructs (14-15 tokens). No evidence
  beyond the names/values supports copied expression. This is a documentable
  residual uncertainty, not proof of copying or independent authorship; no
  identifiers were renamed and no behavior was changed.
- The old `TM1026FingerprintCore` comment is preserved as historical evidence
  in `docs/provenance.md`. It is a historical behavioral reference, not an
  incorporated source file or build dependency. No source, include, symbol,
  dependency, or license was found; a local ZIP search found only the old
  comment. No substantial copied C++ expression was identified. The final
  disposition is a documentable residual uncertainty, not a publication
  blocker absent new concrete source evidence. The match path was not changed.
- ESPHome Python codegen was compared with ESPHome 2026.9.1 and 2024.12.0. The
  exact three-line `new_Pvariable` / `register_component` /
  `register_uart_device` sequence appears in 30 upstream 2026.9.1 components;
  it is standard MIT-licensed framework boilerplate. The repository does not
  pin an ESPHome revision. ESPHome's C++ runtime is GPL-3.0; no runtime source
  is vendored. The unresolved question is whether redistribution of a compiled
  firmware image combining the component with that runtime requires GPL-3.0
  compliance for the image and what source/notice obligations apply. That
  affects firmware distribution, not source publication.
- `THIRD_PARTY_NOTICES.md` records the root-license scope, the standard
  ESPHome Python pattern, the ACK name-level overlap, the historical library
  reference, and the owner-created case files. It is a provenance record, not
  a legal opinion.
- The MIT license applies to project-owned code and documentation, including
  the three owner-created STLs. The owner confirms personal design and reports
  successful 3D printing and assembly; that physical result is owner-reported,
  not independently witnessed. See `LICENSE`, `docs/provenance.md`, and
  `docs/release-decision.md`.

## Not run

- **HACS / hassfest validation:** not run. HACS validation normally uses its
  GitHub Action/Docker environment; hassfest is part of the Home Assistant
  core tooling, not a standalone package in this environment. The local layout
  check above is not a substitute.
- **Home Assistant runtime:** no HA instance was started or modified.
- **C++ host unit tests:** no host-side harness is included. The static
  protocol-contract test reads source text only; `last_status`, `on_error`,
  match/enroll protocol paths, and UART timing remain without direct C++
  execution tests.
- **Minimum Home Assistant version:** not established. No HA runtime matrix or
  compatibility run was available, so no minimum is declared.
- **Independent case print/fit:** no independent slicer, print,
  dimensional-fit, tolerance, or hardware-assembly test was run by this
  repository. The owner reports successful 3D printing and assembly; that is
  owner-reported, not independently witnessed. Mesh topology is not by itself
  a printability result.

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

- Reproducible ESPHome build on a second machine/toolchain: the reference and
  basic builds passed here, but they were not independently repeated
  elsewhere.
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
- HACS/hassfest validation: the brand icon and local layout are present, but
  the official validators have not been run.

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

- Project-owned code, documentation, and the three owner-created STLs are
  licensed under the MIT License; see the root `LICENSE`. The owner confirms
  personal design and reports successful 3D printing and assembly; that is
  owner-reported, not independently witnessed. Third-party dependencies and
  ESPHome runtime code are not relicensed.
- The 11 bare `ACK_*` names/values overlap with `dvb6666/esphome-components`
  (GPL-3.0). No matching comments or substantial implementation expression
  were found, and no evidence beyond the names/values supports copied
  expression. This is a documentable residual uncertainty, not proof of copying
  or independent authorship; the identifiers were not renamed.
- The earlier `TM1026FingerprintCore` mention is a historical behavioral
  reference. No source, author, license, include, symbol, or dependency was
  found, and no substantial copied C++ expression was identified. It is a
  documentable residual uncertainty, not a publication blocker absent new
  concrete source evidence.
- ESPHome codegen uses standard framework APIs. The exact three-line
  `new_Pvariable` / `register_component` / `register_uart_device` sequence
  appears in 30 upstream 2026.9.1 components and is standard MIT-licensed
  boilerplate. `THIRD_PARTY_NOTICES.md` limits that attribution to the standard
  pattern and does not claim that the component as a whole originates from
  ESPHome. ESPHome's C++ runtime is GPL-3.0; no runtime source is vendored.
  Source publication is separate from redistribution of compiled firmware,
  whose GPL-3.0 combined-work question remains for separate review.
- `manifest.json` previously used placeholder `github.com/local` URLs; this
  repository updates only `documentation`, `issue_tracker`, and `codeowners`
  to the real target. The integration domain and version
  (`tzm1026_manager`, `1.2.0`) are unchanged.
- The repository remains private. The source-publication disposition is
  **READY TO CONSIDER PUBLICATION** under the documented MIT scope. See
  `docs/provenance.md` and `docs/release-decision.md` for the full record and
  limitations.

## Repository preparation changes

- Added HACS layout: `custom_components/tzm1026_manager/`, `hacs.json`,
  root `README.md`, `.gitignore`.
- Kept the ESPHome component and examples under `esphome/`, separate from the
  integration.
- Included a sanitized reference YAML; the production YAML with local secrets
  is not included.
- Adapted test loader paths and documentation links to the repository layout.
- Added `docs/provenance.md` and the root MIT `LICENSE`.
- Replaced the old `TM1026FingerprintCore` comment with behavior-only text; no
  runtime behavior was changed.
- Added `THIRD_PARTY_NOTICES.md`, `docs/privacy.md`, `SECURITY.md`, and
  `CHANGELOG.md`.
- Added `custom_components/tzm1026_manager/brand/icon.png` and local HACS
  layout tests.
- Fixed the basic ESPHome example's UART/touch pins for the documented
  ESP32-C3 target after `esphome config` rejected the original pins.
- Added manager tests for unavailable/unknown sensor states and finger ID `0`,
  plus a static C++ protocol-contract test. No integration business logic,
  UART protocol, entity IDs, storage schema, or version was changed.
- Imported the owner-created `Case - TZM1026/` STL files, added a case README,
  and added binary-STL structure/topology tests. The owner confirms personal
  design and reports successful 3D printing and assembly; this is
  owner-reported, not an independent test. No independent print or
  dimensional-fit validation was performed.
- Added `docs/release-decision.md` with the final dispositions and the
  source-publication decision. No tag, release, visibility change, or protocol
  change was made.
