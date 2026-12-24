# Changelog

This file records changes in the repository. No Git tag or GitHub release has
been created. The current integration manifest version is `1.2.0`, but that
number is a manifest value, not evidence of a published release.

## Unreleased

### Public-release preparation

- Replaced the placeholder brand icon with a fingerprint icon
  (`brand/icon.png` 256×256 and `brand/icon@2x.png` 512×512) and added a
  GitHub social-preview image at `docs/assets/social-preview.png`.
- Added `.github/workflows/validate.yaml`: offline unit tests and hassfest
  on push, pull request, nightly schedule, and manual dispatch; the HACS
  action job is skipped while the repository is private and runs
  automatically once it is public. Sorted `manifest.json` keys
  (domain, name, then alphabetical) as hassfest requires.
- Added manifest `categories` (`security_safety.locks_access`,
  `diy_makers.boards_hardware`).
- README now shows the icon and validation/license badges, and the
  README/SECURITY/INSTALL status wording no longer assumes a private
  repository; HACS installation still requires a public repository and
  remains untested until then.

### Documentation and release preparation

- Added privacy and data-handling documentation.
- Added a security-reporting policy without a response-time commitment.
- Added third-party notices and clarified the scope of the root MIT grant.
- Added a repository changelog.
- Corrected the provenance wording about the standard ESPHome Python
  registration pattern.
- Removed obsolete "once the repository exists" wording from the HACS
  instructions.
- Added HACS brand asset under `custom_components/tzm1026_manager/brand/`.
- Added `docs/release-decision.md` with the final dispositions and the
  source-publication decision.
- Preserved the historical `TM1026FingerprintCore` comment as evidence and
  recorded it as a historical behavioral reference with no source, include,
  symbol, dependency, or copied C++ expression found; final disposition is a
  documentable residual uncertainty.
- Clarified that ESPHome's Python codegen is MIT-licensed framework boilerplate
  but its C++ runtime is GPL-3.0; source publication is separate from compiled
  firmware distribution.
- Added the owner-created `Case - TZM1026/` STL files and case README. The owner
  confirms personal design and successful 3D printing and assembly; this is
  owner-reported, not an independent test.
- Added binary-STL structure/topology tests. No independent print or
  dimensional-fit test was performed.
- Recorded the owner-created STLs in the MIT scope and set the final
  source-publication disposition to **READY TO CONSIDER PUBLICATION**. No
  protocol or runtime behavior was changed.

### Examples and tests

- Fixed the basic ESPHome example to use UART/touch pins valid on the
  documented ESP32-C3 target.
- Validated the sanitized reference and basic example with ESPHome 2026.9.1:
  `esphome config` and compile both pass in temporary builds.
- Added manager regression tests for unavailable/unknown sensor states and
  finger ID `0`.
- Added static protocol-contract checks for ACK values, ACK display names, the
  timeout-source overlap, and the non-zero match guard.
- Added case-asset tests for binary STL structure, triangle counts, finite
  vertices, normals, and closed/manifold topology.

## Repository preparation commit `ec4810a`

- Added the root MIT `LICENSE` for project-owned code and documentation.
- Added `docs/provenance.md` and updated verification documentation.
- Replaced the old `TM1026FingerprintCore` comment with behavior-only text;
  runtime behavior was not changed.

## Manifest baseline `1.2.0`

- Integration version recorded in `custom_components/tzm1026_manager/manifest.json`
  and `const.py`. No dated release or tag is recorded for this version.
