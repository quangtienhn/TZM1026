# Public-release decision record

> Status: private, pre-release. **Current decision: NOT READY for public
> release.** This is a technical and provenance record, not a legal opinion.

## Technical evidence vs licensing evidence

The technical preparation is largely complete:

- offline unit tests pass;
- the sanitized reference YAML and basic ESPHome example pass `esphome config`
  and compile with ESPHome 2026.9.1 in temporary builds;
- the case STLs parse as closed, manifold binary meshes;
- HACS/hassfest and independent hardware validation remain unrun.

Technical readiness does not establish licensing clearance. The unresolved
items below are legal/provenance questions, not build failures.

## Dispositions

| Issue | Disposition | Basis |
|---|---|---|
| Exact 11-name bare `ACK_*` set overlapping GPL-3.0 `dvb6666` | **DOCUMENTABLE RESIDUAL UNCERTAINTY** | Names/values match exactly; values are protocol facts; no matching comments or substantial expression found; whether short-name selection is legally substantial requires legal review |
| ESPHome Python three-line registration sequence | **RESOLVED** | Exact contiguous sequence appears in 30 ESPHome 2026.9.1 components; standard MIT-licensed framework boilerplate; narrowly scoped ESPHome MIT notice included |
| ESPHome C++ runtime GPL-3.0 / compiled firmware | **EXTERNAL LEGAL REVIEW REQUIRED** | No runtime source vendored; component includes ESPHome headers and compiles into firmware; derivative/combined-work status and firmware licensing not assessed |
| Historical `TM1026FingerprintCore` reference | **PUBLICATION BLOCKER** | Old comment describes `MATCH_1TON` behavior relative to that library; no source, symbol, dependency, or license found; code-copying cannot be ruled out from current evidence |
| AI-assisted authorship and `quangtienhn` identity | **OWNER DECISION REQUIRED** and **EXTERNAL LEGAL REVIEW REQUIRED** | Owner reports ChatGPT/OpenCode assistance; no legal-name record; AI assistance does not establish ownership or remove third-party rights |
| Owner-provided case STLs | **OWNER DECISION REQUIRED** | Owner supplied the files; no separate license statement; root MIT does not by itself establish ownership or license |
| Root MIT scope and notices | **DOCUMENTABLE RESIDUAL UNCERTAINTY** | Notices accurately limit MIT to project-owned material; GitHub license detection is not a file-level legal determination |
| HACS/hassfest and independent hardware | **BLOCKED** / **NOT RUN** | Private repository prevents HACS install test; no official validator or independent hardware access available |

The `TM1026FingerprintCore` item is the main blocker. The old comment is
evidence of possible behavioral provenance, but it is not proof that library
code was copied. Because the library source and license are unavailable, the
repository cannot responsibly rule copying in or out. A disclaimer alone does
not resolve that question.

## Release options

### Option 1: Public repository with MIT for confirmed project-owned material

Use this only if all of the following are true:

1. The owner confirms the copyright identity and confirms that the case STLs
   are project-owned and intended for the stated license.
2. External legal review clears, or the owner obtains permission for, the
   `TM1026FingerprintCore` question after a source comparison or rights-holder
   contact.
3. External legal review accepts the ACK name-level overlap and the ESPHome
   GPL-3.0 runtime/compiled-firmware position.
4. A public test copy or other authorized method is used to run HACS
   installation and official HACS/hassfest validation.
5. Independent hardware/UART evidence is captured, or the README continues to
   label hardware results as user-reported only.

This option is the least misleading if the material is genuinely project-owned.
It still requires the notices in `THIRD_PARTY_NOTICES.md` and
`docs/provenance.md`.

### Option 2: Public repository with narrower licensing scope

Use this if legal review finds that some material is third-party or cannot be
included under the project's MIT grant:

- keep the MIT scope limited to files confirmed as project-owned;
- exclude the case STLs, or add a separate owner-supplied license;
- remove or reimplement any file found to contain copied or adapted
  third-party expression;
- preserve the applicable third-party license and notices for any included
  material;
- do not describe the repository as wholly MIT-licensed.

This option is more complex for users, but it avoids claiming rights the
project may not have. It is not a substitute for permission to distribute
third-party code.

## Recommendation

**NOT READY — material legal/provenance blocker remains.** Do not change
visibility, publish a release, or create a tag. The technical and case-file
work is safe to keep in the private repository. Public release should be
revisited only after the owner and legal-review conditions above are resolved.

## Residual risks users must be told about

- The exact bare `ACK_*` names overlap a GPL-3.0 project; the values are
  protocol facts, but the origin and legal significance of the names are
  unresolved.
- An old comment references `TM1026FingerprintCore`; its source and license
  are unknown, and the comment suggests possible behavioral provenance.
- ESPHome's C++ runtime is GPL-3.0; the licensing of compiled firmware has not
  been assessed.
- The case STLs are owner-provided and have no separate license confirmation;
  no print, fit, or tolerance validation was performed.
- The code was developed with AI assistance; authorship and ownership are not
  established by that fact.
- HACS/hassfest and independent hardware validation are not complete.
- No legal warranty or non-infringement conclusion is provided.
