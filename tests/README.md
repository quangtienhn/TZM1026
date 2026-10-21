# TZM1026 offline tests (Wave 4 + Wave 5)

Stdlib-only regression tests. No Home Assistant, ESPHome, hardware or network
needed. `test_manager.py` imports the real `manager.py` with minimal
`homeassistant.*` stubs; nothing is mocked inside the module under test except
the clock (`time.time`) where determinism requires it.

## Run (from the repository root, do NOT run inside the package dir)

```sh
# -B avoids writing __pycache__ into the working tree
python -B -m unittest discover -s tests -t .
```

Expected: all tests pass. Python 3.8+ (uses `IsolatedAsyncioTestCase`).

## Coverage

- `test_const_settings.py` — title collapse/normalize edge cases (empty,
  whitespace-only, >30 chars, unicode), `SETTINGS_KEYS` exact content.
- `test_manager.py` — `_to_id`, `_is_ours` (incl. missing `device_id`
  acceptance), match/no-match/lockout/enroll handling, enrollment event
  record/assign/invalid-ID/no-pending paths (Wave 5A), event+status dedupe
  and post-enrollment snapshot refresh with no scan event (Wave 5B), pending
  assign + expiry + 10s dedupe, status-text fallback incl. a locked test
  documenting the status-before-`last_id` read order (hardware check still
  required), people CRUD validation, ID move/unassign, prune/retention/max,
  snapshot, watch-entities tracking, unavailable/unknown status states, finger
  ID `0`, enroll start/cancel service calls.
- `test_settings_sync.py` — AST checks that the allowlist, the WS schema and
  the OptionsFlow fields cover the same keys, and that unknown keys are
  rejected before any config write.
- `test_packaging.py` — manifest keys, version sync, translation coverage,
  and a guard that no `homeassistant` min version is declared without evidence.
- `test_protocol_contract.py` — static source checks for ACK names/values,
  ACK display names, the documented timeout-source overlap, and the non-zero
  match guard. These checks do not execute C++.
- `test_case_assets.py` — binary STL structure, triangle counts, finite
  vertices, non-zero normals, and closed/manifold topology for the
  owner-created case files. These checks do not slice or print the case.

## Not covered (need HAOS / hardware)

- Real WS round-trips, config/options flows UI, panel rendering, static-file
  serving, hassfest/HACS validation, UART behavior, multi-device bus
  crosstalk, and `status`-before-`last_id` ordering on device.
- The C++ component is not exercised by a host-side unit-test harness. Its
  protocol paths are covered only by the static source checks above, the
  recorded ESPHome builds in `docs/verification.md`, and the user's hardware
  report.
- These tests do not cover case printability, dimensional fit, tolerances,
  material, orientation, or slicer acceptance. The owner reports successful
  3D printing and assembly; that is owner-reported, not independently
  witnessed.
