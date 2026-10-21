# Provenance and licensing status

> Status: private, pre-release. **Final source-publication disposition:
> READY TO CONSIDER PUBLICATION** under the documented MIT scope. This document
> records provenance evidence and the limits of the review; it is not a legal
> opinion and does not grant rights beyond the repository's `LICENSE`.

## 1. Scope and baseline

- Repository: `https://github.com/quangtienhn/TZM1026`
- Initial review baseline: `3c5a535ffc1d209d3a52db19c681e4f5e6e37beb`
- Pre-sprint HEAD for the prior update: `6fce067682e2252588cfec2c16a1e5980c859a27`
- Pre-closure HEAD for this final update: `dd8839caa5357546e72a9f4608bb5ef9921d5106`
- Branch: `main`
- Components covered:
  - `custom_components/tzm1026_manager/` — Home Assistant integration.
  - `esphome/components/tzm1026/` — ESPHome C++ component and Python codegen.
  - `esphome/examples/` — example YAML.
  - `device-config/tzm1026-v1-reference.yaml` — sanitized reference YAML.
  - `Case - TZM1026/` — owner-created STL case files.
  - `tests/` — offline standard-library tests.
  - `README.md`, `docs/`, `hacs.json`, and repository configuration.

The tracked tree contained 36 files at the initial baseline, 44 files at the
pre-sprint HEAD, and 50 files at the pre-closure HEAD. The case import added the
three STLs, a case README, a case test, and a release-decision record. Local
build outputs, ZIP archives, the production device YAML, and `src/` are ignored
and are not part of the tracked source. The ignored ZIP and source copies were
searched for the historical library name; they were not treated as release
artifacts.

## 2. Development context

The repository owner reports that the TZM1026 implementation was written with
assistance from ChatGPT and OpenCode and that no C++ was copied from another
project. This is a statement about the development process; it is not
contemporaneous proof of authorship or independent creation.

The old comment quoted in section 5 also shows that the author described the
`MATCH_1TON` behavior relative to an Arduino library named
`TM1026FingerprintCore`. The final disposition treats that as a historical
behavioral reference, not as evidence that library source or a dependency was
incorporated. The comment does not prove copying or independent authorship, and
the library's identity/license remains unverified.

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
| `dvb6666/esphome-components` | commit `c7a0a05a68f0b8af7d824775b88ef667ac8b3411` | GPL-3.0 | ACK macros, comments, header structure, ACK usage | Exact bare `ACK_*` names/values in `fingerprint_sfm.h:18-28` and `sfm_v1_7.cpp:6-16`; order differs; no matching comments; longest exact token run 14 tokens (`while (this->available()) this->read();`) and generic class/parameter sequences; no substantial copied expression identified |
| `Matrixchung/SFM-V1.7` | commit `493272fd7ba57fb7c4fa1664a656eaf0e31ed6bd` | MIT | ACK names/values, protocol semantics | Prefixed `SFM_ACK_*` (`src/sfm.hpp:18-30`); same numeric values; `HWERROR`/`IMGERROR` spellings differ; `recognition_1vN` ignores Q3 and returns the non-zero ID, the same behavior described for the current match path |
| `pangcrd/arduino-TM1026M-lib` | commit `4579e34cedc73a51077f3615def2a81dfd100f32` | No `LICENSE` file observed at the pinned commit or current HEAD | ACK names/values, protocol semantics, status-name switch | Prefixed `TM_ACK_*` (`TM1026M/src/TM1026M.h:29-40`); adds `NO_FINGER 0x09`; `match1N` also ignores Q3 and uses the non-zero ID; `statusName` has a similar generic switch structure, with different display strings; longest exact token run 15 tokens is a generic switch tail |
| ESPHome upstream | tag `2026.9.1`, commit `0b2b16e664ecfc0add37f3435db1c2140b8a687e`; sampled `2024.12.0` | Split license: C++ runtime GPL-3.0; Python and other parts MIT | Python codegen and schema patterns | The exact three-line `new_Pvariable` / `register_component` / `register_uart_device` sequence appears in 30 components in 2026.9.1 (for example `components/daly_bms/__init__.py:39-41`). This is standard framework boilerplate; no broader copied codegen block was identified |

Additional searches:

- GitHub code and commit search for `TM1026FingerprintCore` returned no match.
- No local Arduino library, include, symbol, or build dependency named
  `TM1026FingerprintCore` was found in the tracked tree or ignored working
  copies.
- A search of the ignored ZIP archives found the old comment in
  `tzm1026.zip` (`tzm1026.cpp:484`) but no library source.
- No exact ACK comment block or complete matching ACK switch was found in the
  inspected public files. A similar generic status-name switch exists in the
  unlicensed `pangcrd` project.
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
`dvb6666/esphome-components` exactly. The `dvb6666` header declares them at
`components/fingerprint_sfm/fingerprint_sfm.h:18-28` and repeats them at
`components/sfm_v1_7/sfm_v1_7.cpp:6-16`. The current declaration order is
numeric ascending; the `dvb6666` order differs. No matching comments or
substantial matching switch expression was found.

The exact set is not a generic protocol requirement: `Matrixchung/SFM-V1.7`
uses prefixed `SFM_ACK_*` names and different spellings for hardware/image
errors, while `pangcrd/arduino-TM1026M-lib` uses prefixed `TM_ACK_*` names and
adds `NO_FINGER 0x09`. The bare 11-name set is therefore a name-level
similarity to `dvb6666`, while the numeric values are protocol facts.

The closest exact token overlap found with `dvb6666` was 14 generic tokens
(`while (this->available()) this->read();`); class inheritance and parameter
lists were also generic. The current `ack_name_` switch is structurally similar
to the unlicensed `pangcrd` `statusName` switch, but the display strings differ
and `pangcrd` uses prefixed constants. The longest exact token run with
`pangcrd` was a 15-token generic switch tail. These checks are not an
exhaustive similarity audit.

The overlap is name-level evidence, not proof of copying. The values are
protocol facts; the C identifier spelling is an implementation choice. The
origin of the exact identifier set remains unknown. Whether the selection and
spelling of 11 short names is legally substantial is a legal question that the
technical comparison cannot decide. Renaming the identifiers alone would not
resolve the question if copied expression or structure exists.

## 5. `TM1026FingerprintCore` reference

An earlier comment, found in the ignored `tzm1026.zip` copy at
`tzm1026.cpp:484`, referred to an Arduino library named
`TM1026FingerprintCore`. The key lines were:

```text
// QUAN TRONG: voi lenh MATCH_1TON, thu vien Arduino goc (TM1026FingerprintCore)
// hoan toan KHONG kiem tra byte status (Q3) de quyet dinh match/no-match -
// no chi xet userId (Q1Q2) != 0. ...
```

This is a historical behavioral reference. It describes behavior relative to
the library; it is not an incorporated source file, include, symbol, or build
dependency. It is not proof that library source was copied, and it is not proof
of independent authorship.

No source, author, version, or license for the library was found. No include,
symbol, build dependency, or local library was found in the tracked tree or
ignored working copies. A search of the ignored ZIP archives found only the
old comment in `tzm1026.zip`; it did not contain the library. The library's
identity and license therefore remain unverified; this document does not
conclude that the library never existed or that it had no influence.

The same Q3-ignoring, non-zero-ID match behavior appears in
`Matrixchung/SFM-V1.7` (MIT) and `pangcrd/arduino-TM1026M-lib` (no license
file observed). That makes the behavior non-unique. No substantial copied C++
expression was identified in the bounded comparison. The evidence supports a
historical behavioral reference, not incorporation of third-party source.

The final disposition is **DOCUMENTABLE RESIDUAL UNCERTAINTY**, not a
publication blocker, unless new concrete evidence of incorporated source is
discovered. The comment was replaced with a behavior-only explanation of the
current `MATCH_1TON` handling; the historical reference is preserved here. No
runtime behavior was changed.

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
The same Q3-ignoring behavior is visible in the Matrix and Pang drivers, but no
independent UART trace was captured in this review. The hardware result is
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

The same exact contiguous sequence appears in 30 components in ESPHome
2026.9.1, for example `components/daly_bms/__init__.py:39-41` and
`components/gps/__init__.py:98-100`. This is standard framework boilerplate,
not a unique copied expression. The comparison did not identify a broader
copied codegen block in the sampled files; the project's schema, action
registration, and callback code are project-specific. The comparison is
limited and is not an exhaustive similarity audit.

Because the exact standard sequence is present, `THIRD_PARTY_NOTICES.md`
reproduces the applicable ESPHome MIT text for prudence. That notice is not a
finding that the component as a whole originates from ESPHome, and it is not a
legal conclusion that attribution is mandatory. If later evidence shows that
additional upstream code was copied or adapted, the applicable upstream
licenses and notices must be preserved.

The C++ component includes ESPHome headers and is compiled into ESPHome
firmware, but no ESPHome runtime source is vendored here. ESPHome's C++
runtime is GPL-3.0. The unresolved question is whether redistribution of a
compiled firmware image that combines the component with that runtime is a
combined or derivative work requiring GPL-3.0 compliance for the image, and
what source/notice obligations apply. This affects firmware distribution, not
publication of this source repository, which does not distribute firmware. No
claim is made that compilation alone proves infringement or compatibility.
Legal review is a risk-management step for firmware distribution.

## 8. Licensing decision and scope

Project-owned source code, documentation, and the owner-created STLs in this
repository are licensed under the MIT License; see the root `LICENSE` file.
The copyright line uses the project identity `quangtienhn`, which is the
identity recorded in the
repository's Git history and `manifest.json` codeowner field. No separate
legal-name record was available. Whether that identity is the correct legal
copyright holder is an owner decision, not a fact established by this review.

The root `LICENSE` is the standard MIT grant and does not itself enumerate
files. README, this document, `THIRD_PARTY_NOTICES.md`, and
`docs/release-decision.md` state the intended scope: project-owned material
only. GitHub's repository-level license detection is not a legal determination
that every file or identifier is MIT-licensed.

The intended MIT scope is:

- the Home Assistant integration under `custom_components/tzm1026_manager/`;
- the project-owned ESPHome component source and Python codegen under
  `esphome/components/tzm1026/`;
- the examples, sanitized reference YAML, tests, documentation, and original
  brand icon created for this project;
- the three owner-created STLs in `Case - TZM1026/`.

The owner confirms that the STL files are the owner's own design and reports
successful 3D printing and assembly. That physical result is owner-reported,
not independently witnessed. The owner-created STLs are included in the MIT
scope, consistent with the intended grant for project-owned material.

This MIT grant does not apply to:

- ESPHome runtime code, which retains its upstream split license;
- Home Assistant and its components, which retain their upstream licenses;
- other transitive dependencies, which retain their own licenses;
- any third-party material that is not owned by this project.

No third-party source code is intentionally vendored in this repository. The
known third-party context is the standard ESPHome Python registration pattern,
the name-level ACK overlap with the GPL-3.0 `dvb6666` project, and the
historical `TM1026FingerprintCore` reference. No substantial copied expression
was identified in the comparisons performed. The ACK and historical-reference
questions are documentable residual uncertainties, not evidence of incorporated
source.

The source repository can be considered for public release under this scope.
Compiled firmware distribution is separate: redistribution of an image that
combines the component with ESPHome's GPL-3.0 runtime requires separate review.
Legal review is a risk-management choice for that distribution question and
for the residual uncertainties, not an automatic blocker to source publication.

## 9. Unresolved questions and limitations

- The identity and license of the library referred to as
  `TM1026FingerprintCore` remain unverified. The old comment is a historical
  behavioral reference; no source, include, symbol, dependency, local library,
  or copied C++ expression was found. This is a documentable residual
  uncertainty, not evidence of
  incorporated source. It does not prove copying or independent authorship.
- The origin and legal significance of the exact 11-name bare `ACK_*` set
  remain uncertain. The numeric values are protocol facts; the name-level
  similarity to the GPL-3.0 `dvb6666` project is not proof of copying or
  independent authorship.
- ESPHome's C++ runtime is GPL-3.0. The unresolved question is whether
  redistribution of a compiled firmware image combining the component with that
  runtime requires GPL-3.0 compliance for the image and what source/notice
  obligations apply. This affects firmware distribution, not source
  publication.
- The owner-created case STLs are resolved for this workflow: the owner
  confirms personal design and reports successful 3D printing and assembly.
  That physical result is owner-reported, not independently witnessed. The
  files are included in the MIT scope; no further proof is requested unless a
  concrete contradiction is found.
- The missing ChatGPT history prevents reconstruction of the August–September
  2026 development process. `quangtienhn` is the recorded copyright identity;
  a legal-name confirmation remains optional and is not evidence of third-party
  source inclusion.
- The codegen comparison is sampled and version-limited; it is not exhaustive.
- The `MATCH_1TON` behavior has user-reported hardware confirmation but no
  independent UART trace in this repository.
- HACS installation, official HACS/hassfest validation, HA runtime tests, and
  an independent hardware run remain unverified.
- This review is not legal advice and does not establish ownership,
  non-infringement, or the validity of any license.
- Timestamps, negative similarity results, owner statements, and AI assistance
  are not proof of independent authorship or ownership.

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
- The repository remains private. The source-publication disposition is
  **READY TO CONSIDER PUBLICATION** under the documented MIT scope; no public
  release has been made. Distribution of compiled firmware remains a separate
  question.

## 11. Change log

- 2026-10-20: Added this provenance record; replaced the old
  `TM1026FingerprintCore` comment with behavior-only text; added the MIT
  license for project-owned code and documentation. No protocol behavior was
  changed.
- 2026-10-20: Corrected the codegen record to acknowledge the exact standard
  ESPHome registration sequence, added `THIRD_PARTY_NOTICES.md`, and added
  privacy/security documents. No protocol behavior was changed.
- 2026-10-21: Imported the owner-created STL case files; added case and
  release-decision documentation; rechecked the ACK and ESPHome codegen
  evidence; preserved the old `TM1026FingerprintCore` comment as historical
  evidence; clarified the GPL-3.0 runtime and case-license open questions. No
  protocol or integration behavior was changed.
- 2026-10-21 (final closure): recorded the owner's confirmation that the three
  STLs are the owner's own design and were successfully 3D-printed and
  assembled; included the owner-created STLs in the MIT scope; changed the
  `TM1026FingerprintCore` disposition to documentable residual uncertainty;
  separated source publication from compiled-firmware distribution; set the
  source-publication disposition to **READY TO CONSIDER PUBLICATION**. No
  protocol, integration, or runtime behavior was changed.
