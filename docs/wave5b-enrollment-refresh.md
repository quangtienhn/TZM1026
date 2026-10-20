# Wave 5B — enrollment refresh decision

> Status at the Wave 5 release: the production YAML (with the Wave 5C
> enrolled block) was flashed by the user and reported working in HAOS —
> enrollment, record/assignment, panel refresh, and no duplicate record
> between the event and the status fallback. That is a **user-reported
> hardware result**, not an independent observation in this workspace. The
> offline tests below remain the only automated evidence.

## Current flow (read from shipped source, no assumptions)

```
firmware enroll OK (ENROLL_STEP_3 + ACK)
 -> last_id set/published, trigger_enroll_success(user_id) ......... esphome/components/tzm1026/tzm1026.cpp:569-583
 -> YAML on_enroll_success(id)                                       device YAML (user action)
     prod Wave 5C+: beep + log + HA event enrolled{finger_id}
 -> manager._on_enrolled_event -> _to_id? -> _handle_enrolled ....... custom_components/tzm1026_manager/manager.py:175-215
 -> record KIND_ENROLLED + pending-assign (120 s window) + dedupe 10 s
 -> _changed() -> SIGNAL_CHANGED -> WS subscribe -> panel _loadData
    -> get_data/snapshot -> _renderPeople/_renderHistory ............ custom_components/tzm1026_manager/frontend/tzm1026-panel.js:815-848
parallel: status "Đăng ký thành công" -> _on_status_change ---------- custom_components/tzm1026_manager/manager.py:183-191
          (same _handle_enrolled; dedupe collapses the double fire)
```

## Scan decision: NO scan event on enrolled

- `_handle_enrolled` updates records + people + pending synchronously, then
  `_changed()`; `snapshot()` derives from that same in-memory model, so
  `get_data` is fresh by construction. The panel reloads via its existing WS
  subscription — no polling, no extra fetch, no frontend change needed.
- Emitting `tzm1026_manager_scan` here would add a bus event with no
  consumer benefit today and a duplicate-notification risk (event + status
  fallback); rejected as non-minimal.
- Locked by `test_enrolled_refreshes_snapshot_and_signals` (snapshot shows
  the assignment, pending cleared, dispatcher signaled, zero bus scans).

## Verification status

User-reported (Wave 5): enrolled-event delivery, assignment, panel refresh
and event/status deduplication passed on the real device and HAOS.

Still not independently verified from this workspace: ESPHome 2026.9.1
compile reproducibility, `data_template` rendering, event-vs-status timing
on device, and all other panel runtime behavior. Do NOT treat the example
YAML as a compiled/tested artifact.
