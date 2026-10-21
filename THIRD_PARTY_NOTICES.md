# Third-party notices and license scope

The root [LICENSE](LICENSE) is the MIT license for **project-owned source code
and documentation**. It does not relicense third-party material and is not a
legal determination that every file or identifier in the repository is owned
by this project. See [docs/provenance.md](docs/provenance.md) for the evidence
and limitations, and [docs/release-decision.md](docs/release-decision.md) for
the final source-publication decision.

## Intended MIT scope

The intended MIT scope is:

- the Home Assistant integration under `custom_components/tzm1026_manager/`;
- the project-owned ESPHome component source and Python codegen under
  `esphome/components/tzm1026/`;
- the examples, sanitized reference YAML, tests, documentation, and original
  brand icon created for this project;
- the three owner-created STL files in `Case - TZM1026/`.

The owner confirms that the three STL files are the owner's own design and has
included them in this project's MIT scope. This does not relicense ESPHome
runtime code, Home Assistant, transitive dependencies, or any other
third-party material.

## Not bundled

- **ESPHome** is used as the component framework. Its C++/runtime code
  (`.c`, `.cpp`, `.h`, `.hpp`, `.tcc`, and `.ino` files) is GPL-3.0; its Python
  codebase and other parts are MIT. No ESPHome runtime source is vendored in
  this repository. The component uses public ESPHome APIs at build time.
- **Home Assistant** is used as the integration host. It is licensed under
  Apache-2.0 and is not bundled here.
- Other transitive dependencies remain under their own licenses.

The precise unresolved ESPHome question concerns **redistribution of a
compiled firmware image** that combines the project component with ESPHome's
GPL-3.0 runtime: whether that image is a combined or derivative work requiring
GPL-3.0 compliance for the image, and what source/notice obligations apply.
That is separate from publishing this source repository, which does not
distribute firmware. No claim is made that compilation alone proves
infringement or compatibility.

## Standard ESPHome Python registration pattern

`esphome/components/tzm1026/__init__.py` contains a standard three-line
ESPHome API-registration sequence:

```python
var = cg.new_Pvariable(config[CONF_ID])
await cg.register_component(var, config)
await uart.register_uart_device(var, config)
```

The same exact contiguous sequence appears in 30 components in ESPHome
`2026.9.1` (commit `0b2b16e664ecfc0add37f3435db1c2140b8a687e`), for example
`components/daly_bms/__init__.py:39-41` and
`components/gps/__init__.py:98-100`. It is standard framework boilerplate, not
a unique copied expression. The comparison was sampled, not an exhaustive
similarity audit.

To avoid ambiguity about the standard, MIT-licensed upstream pattern, the
applicable ESPHome MIT text is reproduced below. This attribution is limited
to that standard registration pattern. It is not a claim that the TZM1026
component as a whole originates from ESPHome, and it is not a legal conclusion
that attribution is mandatory.

```text
MIT License

Copyright (c) 2019 ESPHome

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## ACK identifier overlap

The 11 numeric ACK values are corroborated by multiple public protocol drivers
and are treated as protocol facts. The exact bare `ACK_*` identifier set also
matches the `dvb6666/esphome-components` project at commit
`c7a0a05a68f0b8af7d824775b88ef667ac8b3411` (GPL-3.0), at
`components/fingerprint_sfm/fingerprint_sfm.h:18-28` and
`components/sfm_v1_7/sfm_v1_7.cpp:6-16`, with a different declaration order.
No matching comments were found. The closest exact token overlap was 14 generic
tokens (`while (this->available()) this->read();`); no substantial matching
implementation expression was identified. A similar generic status-name switch
exists in the unlicensed `pangcrd/arduino-TM1026M-lib` project.

The exact name/value overlap is not proof of copying, and it is not proof of
independent authorship. No evidence beyond the 11 names and their protocol
values was found to support source-expression copying. Whether the selection
and spelling of 11 short names is legally substantial is a legal question. The
identifiers were not renamed, and renaming alone would not resolve any
copied-expression question. This is recorded as a **documentable residual
uncertainty**; legal review is a risk-management choice, not an automatic
blocker absent evidence of copied expression.

## `TM1026FingerprintCore`

An earlier source comment, found in the ignored `tzm1026.zip` copy, referred
to a library named `TM1026FingerprintCore` and described the `MATCH_1TON`
behavior relative to that library. It is a **historical behavioral reference**,
not an incorporated source file or build dependency.

No source, author, version, or license for that library was found. No include,
symbol, build dependency, or local library was found in the tracked tree or
ignored working copies. A search of the ignored ZIP archives found only the old
comment in `tzm1026.zip`; it did not contain the library. No substantial copied
C++ expression was identified in the bounded comparison. Similar Q3/non-zero-ID
behavior appears in other public TM1026 implementations.

The available evidence therefore supports a historical behavioral reference,
not incorporation of third-party source. It does not prove copying and does not
prove independent authorship. The original library's identity and license
could not be verified; this document does not conclude that the library never
existed or that it had no influence. This is a **documentable residual
uncertainty**, not a publication blocker, unless new concrete evidence of
incorporated source is discovered.

## Owner-created case files

`Case - TZM1026/` contains three STL files that the owner confirms are the
owner's own design. The owner reports that the design was 3D-printed and
successfully assembled. That physical validation is owner-reported, not an
independently witnessed test. The separate mesh checks are documented in
`Case - TZM1026/README.md` and `docs/verification.md`.

The three owner-created STLs are included in the intended MIT scope. No
printer, material, slicer, orientation, tolerance, or test-condition details
were supplied, and none are invented here.

## No legal opinion

This notice is a provenance record, not legal advice and not a claim of legal
certainty. The source repository can be considered for public release with the
scope and notices above. The remaining legal question concerns redistribution
of compiled firmware combining the project component with ESPHome's GPL-3.0
runtime; that question affects firmware distribution, not publication of this
source repository. Legal review is a risk-management choice for that
distribution question and for the residual ACK and historical-reference
uncertainties.
