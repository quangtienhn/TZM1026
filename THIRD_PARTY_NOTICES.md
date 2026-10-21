# Third-party notices and license scope

The root [LICENSE](LICENSE) is the MIT license for **project-owned source code
and documentation**. It does not relicense third-party material and is not a
legal determination that every file or identifier in the repository is owned
by this project. See [docs/provenance.md](docs/provenance.md) for the evidence
and limitations, and [docs/release-decision.md](docs/release-decision.md) for
the current release options.

## Intended scope

The intended MIT scope is the Home Assistant integration, the project-owned
ESPHome component source and Python codegen, the examples, the sanitized
reference YAML, the tests, the documentation, and the original brand icon. It
does not include third-party dependencies, ESPHome runtime code, or
owner-provided case files whose ownership and license have not been confirmed.

## Not bundled

- **ESPHome** is used as the component framework. Its C++/runtime code
  (`.c`, `.cpp`, `.h`, `.hpp`, `.tcc`, and `.ino` files) is GPL-3.0; its Python
  codebase and other parts are MIT. No ESPHome runtime source is vendored in
  this repository. The component uses public ESPHome APIs at build time. The
  license status of a firmware image compiled with the GPL-3.0 runtime has not
  been assessed; that is a legal question.
- **Home Assistant** is used as the integration host. It is licensed under
  Apache-2.0 and is not bundled here.
- Other transitive dependencies remain under their own licenses.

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
applicable ESPHome MIT text is reproduced below. This is not a claim that the
TZM1026 component as a whole originates from ESPHome, and it is not a legal
conclusion that attribution is mandatory.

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

This is a name-level provenance question, not proof of copying. The origin of
the exact identifier set remains unresolved, and whether the selection and
spelling of 11 short names is legally substantial is a legal question. The
identifiers were not renamed, and renaming alone would not resolve any
copied-expression question.

## `TM1026FingerprintCore`

An earlier source comment, found in the ignored `tzm1026.zip` copy, referred
to a library named `TM1026FingerprintCore` and described the `MATCH_1TON`
behavior relative to that library. The comment is evidence of possible
behavioral provenance; it is not proof that library source was copied.

No source, author, version, or license for that library was found. No include,
symbol, build dependency, or local library was found in the tracked tree or
ignored working copies. A search of the ignored ZIP archives found only the old
comment in `tzm1026.zip`; it did not contain the library. The comment was
replaced with behavior-only text, and the historical reference is preserved in
[docs/provenance.md](docs/provenance.md). This repository does not conclude that
the library never existed or that it had no influence.

## Owner-provided case files

`Case - TZM1026/` contains three STL files supplied by the project owner. No
separate license file or written license statement for the case design was
found. The root MIT notice does not by itself establish that these design files
are owned by the project or licensed under MIT. Owner confirmation is required
before any public release.

## No legal opinion

This notice is a provenance record, not legal advice. External legal review is
still required before any public release to assess the ACK name-level overlap,
the historical `TM1026FingerprintCore` reference, the standard ESPHome pattern
and notice question, the GPL-3.0 runtime/compiled-firmware question, the scope
of the root MIT grant, the case-file ownership/license, AI-assisted authorship,
and the copyright-holder identity.
