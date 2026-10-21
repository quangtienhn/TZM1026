# Public-release decision record

> Status: private, pre-release. **Final source-publication disposition:
> READY TO CONSIDER PUBLICATION.** This is a technical and provenance record,
> not a legal opinion and not a claim of legal certainty.

## Technical readiness

The technical evidence is sufficient to consider publishing the source, with
the gaps below stated honestly:

- **PASS:** offline unit tests, 75/75.
- **PASS:** ESPHome 2026.9.1 `esphome config` and compile for the sanitized
  reference and basic example, previously recorded in temporary builds.
- **PASS:** binary STL structure, triangle counts, finite vertices, non-zero
  normals, and closed/manifold topology.
- **OWNER-REPORTED / OWNER-CONFIRMED:** the owner designed the case and has
  successfully 3D-printed and assembled it. This is not an independently
  witnessed print or fit test.
- **NOT RUN / BLOCKED:** HACS installation, official HACS/hassfest validation,
  Home Assistant runtime tests, independent hardware/UART validation, C++ host
  tests, and a minimum Home Assistant version declaration.

The technical gaps do not show a defect in the committed source. They limit
the claims that may be made about installation and hardware coverage.

## Licensing and publication readiness

**READY TO CONSIDER PUBLICATION for the source repository.** No actual
third-party source file, include, symbol, build dependency, or vendored runtime
was identified. The remaining uncertainties are name-level or historical
references, not evidence that third-party source is present in the repository.
Accurate provenance and license-scope documentation are therefore sufficient
for a source-publication decision, while the separate firmware-distribution
question remains open.

This does not mean the repository is legally cleared or that publication has
occurred. It means the evidence supports considering publication under the
stated MIT scope.

## Final dispositions

| Issue | Disposition | Basis |
|---|---|---|
| Owner-created STL case files | **RESOLVED** | Owner confirms personal design and successful 3D printing/assembly; owner-reported physical validation; owner-created STLs included in the MIT scope; mesh checks are separately documented |
| ESPHome Python three-line registration sequence | **RESOLVED** | Exact contiguous sequence appears in 30 ESPHome 2026.9.1 components; standard MIT-licensed framework boilerplate; narrowly scoped ESPHome MIT notice included |
| ESPHome C++ runtime / compiled firmware | **DOCUMENTABLE RESIDUAL UNCERTAINTY** | No runtime source vendored; source publication is separate from redistribution of a compiled firmware image; the combined-work/GPL-3.0 question for firmware distribution remains unresolved |
| Exact 11-name bare `ACK_*` overlap | **DOCUMENTABLE RESIDUAL UNCERTAINTY** | Names/values match `dvb6666`; values are protocol facts; no evidence beyond names/values supports copied expression; not proof of copying or independent authorship; no rename |
| Historical `TM1026FingerprintCore` reference | **DOCUMENTABLE RESIDUAL UNCERTAINTY** | Historical behavioral reference; no source, include, symbol, dependency, local library, or copied C++ expression found; library identity/license unverified; not proof of copying or independent authorship |
| Root MIT scope and notices | **RESOLVED** | README, LICENSE scope, third-party notices, provenance, and verification consistently identify project-owned material, including the owner-created STLs, and exclude third-party material |
| AI-assisted authorship / `quangtienhn` identity | **DOCUMENTABLE RESIDUAL UNCERTAINTY** | AI assistance does not establish ownership; `quangtienhn` is the recorded copyright identity; a legal-name confirmation remains optional and is not evidence of third-party source inclusion |
| HACS/hassfest and independent hardware | **BLOCKED / NOT RUN** | Private repository prevents HACS install test; no official validator, HA runtime, or independent hardware access was available |

## Source publication vs firmware distribution

The unresolved ESPHome question is precise:

> If a compiled firmware image combines the project-owned component with
> ESPHome's GPL-3.0 runtime, is that image a combined or derivative work that
> requires GPL-3.0 compliance for the image, and what source/notice obligations
> apply to its redistribution?

This affects **distribution of compiled firmware**, not publication of this
source repository. The repository does not distribute firmware or ESPHome
runtime source. No claim is made that compilation alone proves infringement or
compatibility. A separate review is appropriate before distributing compiled
firmware images.

## MIT scope

The intended MIT scope is:

- the Home Assistant integration under `custom_components/tzm1026_manager/`;
- the project-owned ESPHome component source and Python codegen under
  `esphome/components/tzm1026/`;
- the examples, sanitized reference YAML, tests, documentation, and original
  brand icon;
- the three owner-created STL files in `Case - TZM1026/`.

The MIT grant does not relicense ESPHome runtime code, Home Assistant,
transitive dependencies, or any other third-party material. ESPHome's Python
registration-pattern attribution is limited to the standard three-line
sequence. The ACK overlap and the historical `TM1026FingerprintCore` reference
are documented as residual uncertainties, not as proof of copying or
independent authorship.

## Remaining owner/legal decisions

1. **Owner:** make the final decision to publish the source repository, or keep
   it private.
2. **Owner/legal:** before distributing a compiled firmware image, review the
   ESPHome GPL-3.0 combined-work question and any source/notice obligations.
3. **Owner (optional):** confirm whether `quangtienhn` is the desired legal
   copyright identity or provide another identity for the copyright notice.
4. **Owner/technical:** if HACS or independent hardware claims are desired,
   run a public test copy/HACS-hassfest validation and independent hardware/UART
   validation. Otherwise continue to label those results as unrun.

No further proof of case ownership or physical fit is requested unless a
concrete contradiction is discovered.

## Residual risks

- The exact bare `ACK_*` names overlap a GPL-3.0 project; the values are
  protocol facts, but the origin and legal significance of the names remain
  uncertain.
- The historical `TM1026FingerprintCore` reference cannot be fully verified;
  its identity and license are unknown, and it cannot be proven whether the
  current implementation copied code, copied behavior, or was written
  independently.
- ESPHome's GPL-3.0 runtime and compiled-firmware distribution remain a
  separate legal question.
- The code was developed with AI assistance; authorship and ownership are not
  established by that fact.
- HACS/hassfest, HA runtime, independent hardware/UART, and C++ host tests are
  not complete.
- No legal warranty or non-infringement conclusion is provided.

## Recommendation

**READY TO CONSIDER PUBLICATION** for the source repository, under the MIT
scope and notices documented here. Do not represent this as legal clearance.
Keep the repository private until the owner makes the publication decision.
Do not distribute compiled firmware without separately reviewing the
ESPHome GPL-3.0 question.
