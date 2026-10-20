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
  snapshot, watch-entities tracking, enroll start/cancel service calls.
- `test_settings_sync.py` — AST checks that the allowlist, the WS schema and
  the OptionsFlow fields cover the same keys, and that unknown keys are
  rejected before any config write.
- `test_packaging.py` — manifest keys, version sync, translation coverage,
  and a guard that no `homeassistant` min version is declared without evidence.

## Not covered (need HAOS / hardware)

- Real WS round-trips, config/options flows UI, panel rendering, static-file
  serving, hassfest/HACS validation, ESPHome compile + UART behavior,
  multi-device bus crosstalk, `status`-before-`last_id` ordering on device.
- C++ changes in this wave are verified by code re-reading only (no
  toolchain in this environment).
