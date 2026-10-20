# Third-party notices and license scope

The root [LICENSE](LICENSE) is the MIT license for **project-owned source code
and documentation**. It does not relicense third-party material and is not a
legal determination that every file or identifier in the repository is owned
by this project. See [docs/provenance.md](docs/provenance.md) for the evidence
and limitations.

## Not bundled

- **ESPHome** is used as the component framework. Its C++/runtime code
  (`.c`, `.cpp`, `.h`, `.hpp`, `.tcc`, and `.ino` files) is GPL-3.0; its Python
  codebase and other parts are MIT. No ESPHome runtime source is vendored in
  this repository. The component uses public ESPHome APIs at build time.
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

The same standard sequence appears in sampled ESPHome components. The sampled
comparison used ESPHome tag `2026.9.1` (commit
`0b2b16e664ecfc0add37f3435db1c2140b8a687e`) and sampled `2024.12.0` for
historical context. The comparison did not identify substantial unique copied
expression; it was not an exhaustive similarity audit.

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
`c7a0a05a68f0b8af7d824775b88ef667ac8b3411` (GPL-3.0), with a different
declaration order. No matching comments or substantial matching switch
expression was identified.

This is a name-level provenance question, not proof of copying. The origin of
the exact identifier set remains unresolved. The identifiers were not renamed,
and renaming alone would not resolve any copied-expression question.

## `TM1026FingerprintCore`

An earlier source comment referred to a library named
`TM1026FingerprintCore`. No source, author, version, or license for that
library was found, and no code from it is included here. The comment was
replaced with behavior-only text. This repository does not conclude that the
library never existed.

## No legal opinion

This notice is a provenance record, not legal advice. External legal review is
still required before any public release to assess the ACK name-level overlap,
the standard ESPHome pattern and notice question, the scope of the root MIT
grant, AI-assisted authorship, and the copyright-holder identity.
