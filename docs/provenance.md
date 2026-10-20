# Provenance and licensing status

> Status: private, pre-release. The repository is not ready for a public
> release. This document records provenance evidence and the limits of the
> review; it is not a legal opinion and does not grant rights beyond the
> repository's `LICENSE`.

## 1. Scope and baseline

- Repository: `https://github.com/quangtienhn/TZM1026`
- Baseline commit for this review: `3c5a535ffc1d209d3a52db19c681e4f5e6e37beb`
- Branch: `main`
- Components covered:
  - `custom_components/tzm1026_manager/` — Home Assistant integration.
  - `esphome/components/tzm1026/` — ESPHome C++ component and Python codegen.
  - `esphome/examples/` — example YAML.
  - `device-config/tzm1026-v1-reference.yaml` — sanitized reference YAML.
  - `tests/` — offline standard-library tests.
  - `README.md`, `docs/`, `hacs.json`, and repository configuration.

The tracked tree contains 36 files at the baseline. Local build outputs, ZIP
archives, the production device YAML, and `src/` are ignored and are not part
of the tracked source.

## 2. Development context

The repository owner reports that the TZM1026 implementation was written with
assistance from ChatGPT and OpenCode and that no C++ was copied from another
project. This is a statement about the development process; it is not
contemporaneous proof of authorship or independent creation.

The available records do not contain a complete authorship history:

- An exported Home Assistant component archive contains source entries dated
  2026-08-23 and 2026-09-05 and was modified on 2026-09-11. It shows that the
  source existed before the OpenCode work, but it does not establish who wrote
  it or whether any third-party code was consulted.
- OpenCode records begin on 2026-10-12. The first TZM1026 command appears on
  2026-10-14, during audit activity. No earlier OpenCode session containing the
  source was found.
- No ChatGPT conversation export or saved prompt covering the August–September
  2026 development was found.

These dates are used only for chronology. They are not proof of authorship.
AI assistance does not, by itself, establish ownership or invalidate copyright;
the applicable provider terms and the human contribution require separate
review.

## 3. Public sources examined

| Source | Reference | License observed | What was compared | Result |
|---|---|---|---|---|
| `dvb6666/esphome-components` | commit `c7a0a05a68f0b8af7d824775b88ef667ac8b3411` | GPL-3.0 | ACK macros, comments, header structure, ACK usage | Exact bare `ACK_*` names/values; order differs; no matching comments or substantial expression found |
| `Matrixchung/SFM-V1.7` | commit `493272fd7ba57fb7c4fa1664a656eaf0e31ed6bd` | MIT | ACK names/values, protocol semantics | Prefixed `SFM_ACK_*`; same numeric values; different names |
| `pangcrd/arduino-TM1026M-lib` | commit `4579e34cedc73a51077f3615def2a81dfd100f32` | No `LICENSE` file observed | ACK names/values, protocol semantics | Prefixed `TM_ACK_*`; adds `NO_FINGER 0x09`; no license file observed |
| ESPHome upstream | tag `2026.9.1`, commit `0b2b16e664ecfc0add37f3435db1c2140b8a687e`; sampled `2024.12.0` | Split license: C++ runtime GPL-3.0; Python and other parts MIT | Python codegen and schema patterns | Standard framework APIs, including the standard `new_Pvariable` / `register_component` / `register_uart_device` registration sequence; no substantial unique copied expression identified in the sampled files |

Additional searches:

- GitHub code and commit search for `TM1026FingerprintCore` returned no match.
- No local Arduino library or build dependency named `TM1026FingerprintCore`
  was found.
- No exact ACK comments or matching ACK switch expression were found in the
  inspected public files.
- A static contract test now asserts the ACK names and values; it is a source
  guard, not evidence about copying or runtime behavior.

These are negative search results. They do not prove independent creation and
do not rule out unknown upstream code.

## 4. ACK name/value overlap

The current header defines:

| Identifier | Value |
|---|---:|
| `ACK_SUCCESS` | `0x00` |
| `ACK_FAIL` | `0x01` |
| `ACK_FULL` | `0x04` |
| `ACK_NOUSER` | `0x05` |
| `ACK_USER_EXIST` | `0x07` |
| `ACK_TIMEOUT` | `0x08` |
| `ACK_HARDWAREERROR` | `0x0A` |
| `ACK_IMAGEERROR` | `0x10` |
| `ACK_ALGORITHMFAIL` | `0x11` |
| `ACK_HOMOLOGYFAIL` | `0x12` |
| `ACK_BREAK` | `0x18` |

These 11 identifiers and values match the bare `ACK_*` set in
`dvb6666/esphome-components` exactly. The current declaration order is numeric
ascending; the `dvb6666` order differs. No matching comments or substantial
matching switch expression were found.

The overlap is name-level evidence, not proof of copying. The values are
protocol facts also corroborated by other drivers; the C identifier spelling
is an implementation choice. The origin of the exact identifier set remains
unknown. Renaming the identifiers alone would not resolve the question if
copied expression or structure exists.

## 5. `TM1026FingerprintCore` reference

An earlier comment in `tzm1026.cpp` referred to an Arduino library named
`TM1026FingerprintCore`. No source, author, version, or license for that
library was found. The reference was comment-only: there was no include,
symbol, build dependency, or local library in the tracked tree.

This document does not conclude that the library never existed. It also does
not establish that the library was consulted. The comment was replaced with a
behavior-only explanation of the current `MATCH_1TON` handling; no runtime
behavior was changed.

## 6. Protocol facts and implementation-specific expression

The following values are protocol-level facts corroborated by the public
drivers inspected. The exact identifier spelling and the internal enum are
implementation-specific.

| Code | Value | Meaning used by protocol drivers | Current use |
|---|---:|---|---|
| Success | `0x00` | Command successful | Generic success gate |
| Failure | `0x01` | Command failed | Mapping; enrollment retry; synthetic failure |
| Full | `0x04` | Database full | Mapping; synthetic no-unused-ID |
| No user | `0x05` | User does not exist | Delete and role paths |
| User exists | `0x07` | User already exists | Mapping only |
| Timeout | `0x08` | Image collection timeout | Mapping; also local command/UART timeout |
| Hardware error | `0x0A` | Hardware error | Mapping only |
| Image error | `0x10` | Image error | Mapping only |
| Algorithm failure | `0x11` | Algorithm / spoof-attack failure | Mapping only |
| Homology failure | `0x12` | Homology check failed | Mapping only |
| Break | `0x18` | Stop current command | Mapping only |

Other public drivers also list `0x09` (`NO_FINGER`), `0x13`
(`SERIALTIMEOUT`), and `0x14` (`IDLE`); the current enum does not define them.

`ACK_TIMEOUT` is used both for the module's image-collection timeout and for
local operation/UART timeout paths. The numeric value and the externally
visible status/error behavior are retained for compatibility. A consumer that
inspects only the numeric `last_status` value cannot distinguish the source;
the accompanying error text (`OPERATION_TIMEOUT` or `UART_TIMEOUT`) is the
available distinction. No verified bug required changing this behavior, so it
is documented as a known limitation rather than corrected by assumption.

The `MATCH_1TON` path handles `MATCH_STEP` before the generic ACK check and
treats a non-zero `user_id` as a match. That behavior is retained unchanged.
No independent UART trace was captured in this review. The hardware result is
user-reported, not independently observed here.

## 7. ESPHome Python codegen comparison

The repository documentation references ESPHome 2026.9.1, but the repository
does not pin an ESPHome revision. The comparison used the upstream tag
`2026.9.1` (commit `0b2b16e664ecfc0add37f3435db1c2140b8a687e`) and sampled
`2024.12.0` for historical context.

ESPHome's license is split: the C++ runtime source is GPL-3.0; the Python
codebase and other parts are MIT. The TZM1026 Python codegen uses standard
ESPHome APIs (`cg`, `cv`, `uart`, `automation`, `pins`) and standard schema
patterns.

An exact standard registration sequence is present at
`tzm1026/__init__.py:87-89`:

```python
var = cg.new_Pvariable(config[CONF_ID])
await cg.register_component(var, config)
await uart.register_uart_device(var, config)
```

The same standard sequence appears in sampled ESPHome components. This is a
common API-registration idiom, not a substantial unique copied expression. The
comparison did not identify a broader copied codegen block: the callback loop
in `tzm1026/__init__.py` differs from the `automation.CallbackAutomation`
pattern used by the sampled 2026.9.1 component. The comparison is limited and
is not an exhaustive similarity audit.

Because the exact standard sequence is present, `THIRD_PARTY_NOTICES.md`
reproduces the applicable ESPHome MIT text for prudence. That notice is not a
finding that the component as a whole originates from ESPHome, and it is not a
legal conclusion that attribution is mandatory. If later evidence shows that
additional upstream code was copied or adapted, the applicable upstream
licenses and notices must be preserved.

## 8. Licensing decision and scope

Project-owned source code and documentation in this repository are licensed
under the MIT License; see the root `LICENSE` file. The copyright line uses the
project identity `quangtienhn`, which is the identity recorded in the
repository's Git history and `manifest.json` codeowner field. No separate
legal-name record was available.

The root `LICENSE` is the standard MIT grant and does not itself enumerate
files. README, this document, and `THIRD_PARTY_NOTICES.md` state the intended
scope: project-owned material only. GitHub's repository-level license
detection is not a legal determination that every file or identifier is
MIT-licensed. `THIRD_PARTY_NOTICES.md` records the known third-party context,
including the standard ESPHome Python registration pattern and the ACK
name-level overlap.

This MIT grant does not apply to:

- ESPHome runtime code, which retains its upstream split license.
- Home Assistant and its components, which retain their upstream licenses.
- Other transitive dependencies, which retain their own licenses.
- Any third-party material that is not owned by this project.

The unresolved name-level ACK overlap with the GPL-3.0 `dvb6666` project is
recorded above. No substantial copied expression was identified. This is not a
legal conclusion; a legal review is recommended before any public release.

## 9. Unresolved questions and limitations

- The source, author, and license of `TM1026FingerprintCore`, if it exists,
  remain unknown.
- The origin of the exact 11-name `ACK_*` set remains unknown.
- The missing ChatGPT history prevents reconstruction of the August–September
  2026 development process.
- The codegen comparison is sampled and version-limited; it is not exhaustive.
- The `MATCH_1TON` behavior has user-reported hardware confirmation but no
  independent UART trace in this repository.
- Local ZIPs and ignored source copies were not audited as release artifacts.
- This review is not legal advice and does not establish ownership,
  non-infringement, or the validity of any license.
- Timestamps, negative similarity results, and owner statements are not proof
  of independent authorship.

## 10. Third-party attribution and license policy

- Do not remove or replace third-party copyright or license notices.
- Do not relicense third-party code under MIT.
- If GPL-3.0 code is included or adapted, comply with its terms and treat the
  affected files as GPL-3.0-compatible; do not apply MIT to those files.
- If permission or attribution is obtained, record the permission, date, and
  required notice in the repository.
- Dependencies such as ESPHome, Home Assistant, and their transitive packages
  are not granted by this repository. Verify their licenses for the versions
  used and preserve required notices if distributing a combined work.
- The repository remains private and pre-release. No public-release claim is
  made by this document.

## 11. Change log

- 2026-10-20: Added this provenance record; replaced the unverified
  `TM1026FingerprintCore` comment with behavior-only text; added the MIT
  license for project-owned code and documentation. No protocol behavior was
  changed.
- 2026-10-20: Corrected the codegen record to acknowledge the exact standard
  ESPHome registration sequence, added `THIRD_PARTY_NOTICES.md`, and added
  privacy/security documents. No protocol behavior was changed.
