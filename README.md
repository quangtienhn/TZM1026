<p align="center">
  <img src="custom_components/tzm1026_manager/brand/icon.png" alt="TZM1026 Fingerprint Manager icon" width="128">
</p>

# TZM1026 Fingerprint Manager

[![Validate](https://github.com/quangtienhn/TZM1026/actions/workflows/validate.yaml/badge.svg)](https://github.com/quangtienhn/TZM1026/actions/workflows/validate.yaml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Home Assistant custom integration for TZM1026 fingerprint modules, plus the
ESPHome component that talks to the module over UART.

> **Status: pre-release.** No GitHub release or tag has been published yet;
> the manifest version is `1.2.0`. The source-publication disposition is
> **READY TO CONSIDER PUBLICATION** under the documented MIT scope; see
> [docs/release-decision.md](docs/release-decision.md). Project-owned code,
> documentation, and the owner-created STL case files are MIT-licensed;
> third-party dependencies keep their own licenses. Hassfest and the offline
> tests run in CI (see the Validate badge); HACS validation, a HACS
> installation test, and independent hardware/UART validation remain unrun
> until the repository is public.
>
> The owner confirms the case design was 3D-printed and assembled successfully.
> That is **owner-reported**, not an independently witnessed test. The Wave 5C
> configuration was flashed by the user and reported working in HAOS
> (enrollment, record/assignment, panel refresh, event/status dedupe). That is
> also a **user-reported hardware result**, not an independent observation by
> this repository's tooling. The sanitized reference configuration and the
> basic example pass `esphome config` and compile with ESPHome 2026.9.1 in
> temporary builds. See `docs/verification.md`.

## What is in this repository

| Path | Purpose |
|---|---|
| `custom_components/tzm1026_manager/` | Home Assistant integration; this is the only directory HACS installs |
| `esphome/components/tzm1026/` | ESPHome external component (manual install, separate from HACS) |
| `esphome/examples/` | Example ESPHome YAML (not production config) |
| `device-config/tzm1026-v1-reference.yaml` | Sanitized reference device YAML; secrets are `!secret` references |
| `Case - TZM1026/` | Owner-designed STL case files; MIT-licensed with project-owned material; owner reports successful print/assembly |
| `docs/` | Event contract, enrollment-refresh, install, provenance, release decision, verification |
| `tests/` | Stdlib-only offline regression tests |

The production device YAML (`tzm1026-v1.yaml`) is **not** part of this
repository because it contains device-specific settings and local secrets.
Only the sanitized reference is included.

## HACS installation (integration only)

Repository: `https://github.com/quangtienhn/TZM1026`

1. HACS → Integrations → ⋮ → Custom repositories.
2. Add `https://github.com/quangtienhn/TZM1026` with category **Integration**.
3. Install **TZM1026 Fingerprint Manager**.
4. Restart Home Assistant.
5. Settings → Devices & services → Add integration → **TZM1026 Fingerprint
   Manager**.

HACS installs only `custom_components/tzm1026_manager/`. It does **not**
install the ESPHome component, the examples, or the reference YAML.

**HACS installation is not tested yet.** HACS documentation states that only
**public** GitHub repositories work with HACS, so installation can only be
tested once this repository is public. Brand assets are present at
`custom_components/tzm1026_manager/brand/icon.png` (256×256) and
`icon@2x.png` (512×512). The `Validate` workflow
(`.github/workflows/validate.yaml`) runs the offline test suite and hassfest
on every push and pull request; the HACS action job is skipped while the
repository is private (it can only validate public repositories) and starts
running automatically once the repository is public. Check the badge above
for the current result instead of assuming a pass.

No minimum Home Assistant version is declared: none has been verified.

## ESPHome component (manual install)

HACS and ESPHome are separate install paths.

1. Copy `esphome/components/tzm1026/` into the `components/` directory used by
   your ESPHome configuration, or point `external_components` at a local copy:

   ```yaml
   external_components:
     - source:
         type: local
         path: components
       components: [tzm1026]
   ```

2. Copy the relevant blocks from `esphome/examples/tzm1026-basic.yaml`.
3. For history and enrollment events, forward the component events to Home
   Assistant; see `esphome/examples/tzm1026-events.example.yaml` and
   `docs/event-contract.md`.
4. Do not copy `device-config/tzm1026-v1-reference.yaml` blindly. Adjust pins,
   board, `external_components.path`, and define every `!secret` first.

Target used during development: ESPHome 2026.9.1, `esp32-c3-devkitm-1`,
ESP-IDF. The reference configuration and basic example pass `esphome config`
and compile with that version; evidence is in `docs/verification.md`.

## Enrollment event

The integration consumes `esphome.fingerprint_enrolled` with a `finger_id` in
the range 1–65535. The tested wiring forwards the component's `on_enroll_success`
argument:

```yaml
on_enroll_success:
  - script.execute: beep_match
  - logger.log:
      format: "TM1026 ENROLL OK - ID=%u"
      args: [id]
  - homeassistant.event:
      event: esphome.fingerprint_enrolled
      data_template:
        finger_id: '{{ finger_id_val }}'
      variables:
        finger_id_val: !lambda 'return id;'
```

Do not add `device_id` unless you know the exact Home Assistant device registry
ID. Events without it are accepted for a single managed device.

## Tests

From the repository root:

```sh
python -B -m unittest discover -s tests -t .
```

Expected: **75 tests pass**. The suite needs no Home Assistant, ESPHome,
hardware, or network. Protocol-contract tests read C++ source text; they do not
execute the component. Case tests parse STL structure only; they do not slice
or print. The owner reports successful 3D printing and assembly (owner-reported,
not independently witnessed).

## Verification and limitations

- Offline unit tests: **75/75 pass**.
- ESPHome 2026.9.1: `esphome config` and compile **PASS** for both the
  sanitized reference and the basic example; firmware artifacts were generated
  in separate temporary builds.
- Case STLs: binary format, triangle counts, finite vertices, closed manifold
  meshes **PASS**; owner reports successful 3D printing and assembly
  (owner-reported, not independently witnessed).
- Hassfest validation: runs in CI via the `Validate` workflow. HACS action
  validation and a HACS **installation** test still require the repository
  to be public.
- HAOS/hardware: **user-reported PASS** for Wave 5C; not independently
  observed.
- Lockout: the shipped firmware has no lockout logic; the integration's
  lockout event has no producer.
- Multi-device events, `status`/`last_id` ordering, and the entity-domain
  mapping for `status`/`error` still need runtime checks.
- A success ACK carrying `user_id = 0` would emit `finger_id: '0'`; the manager
  rejects it, so no assignment occurs. Not changed here.

See `docs/verification.md` for details.

## Secrets

Never commit `secrets.yaml` or the production device YAML. The included
reference YAML uses `!secret` for every password/SSID/API key reference.
`.gitignore` also excludes common runtime, cache, build, and archive files.

## Privacy and security

The integration stores person names, finger IDs, and scan history in Home
Assistant storage. It does not store fingerprint images or templates. Retention
defaults, deletion behavior, admin access, backups, and logging are described
in [docs/privacy.md](docs/privacy.md).

Security reporting guidance and scope are in [SECURITY.md](SECURITY.md).

## Licensing / provenance

Project-owned code, documentation, and the three owner-created STLs are
licensed under the MIT License; see [LICENSE](LICENSE). The owner confirms the
STLs are the owner's own design and reports successful 3D printing and
assembly; that physical result is owner-reported, not independently witnessed.
The MIT grant does not relicense ESPHome runtime code, Home Assistant,
dependencies, or any other third-party material. The scope, standard ESPHome
Python registration pattern, ACK name-level overlap, and historical
`TM1026FingerprintCore` reference are recorded in
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

The provenance evidence and the limits of the audit are in
[docs/provenance.md](docs/provenance.md). The ACK overlap is not proof of
copying and not proof of independent authorship; the historical
`TM1026FingerprintCore` reference is a documentable residual uncertainty, not
an incorporated source file or build dependency. The source-publication
decision is **READY TO CONSIDER PUBLICATION** under the documented MIT scope;
see [docs/release-decision.md](docs/release-decision.md). No GitHub release
has been published yet. Repository-level GitHub
license detection is not a legal determination that every file or identifier
is MIT-licensed.

Compiled firmware distribution is a separate question: this repository does
not distribute firmware, and redistribution of an image combining the
component with ESPHome's GPL-3.0 runtime requires separate review. No legal
certainty is claimed.

## Repository layout

```text
.
├── custom_components/tzm1026_manager/   # HACS-installed integration only
│   └── brand/                           # icon.png (256) + icon@2x.png (512)
├── esphome/
│   ├── components/tzm1026/              # ESPHome component (manual)
│   └── examples/                        # Example YAML
├── device-config/
│   └── tzm1026-v1-reference.yaml        # Sanitized reference only
├── Case - TZM1026/
│   ├── Case.STL                         # Owner-designed main case
│   ├── Cover 1.STL                      # Owner-designed cover variant
│   ├── Cover 2.STL                      # Owner-designed cover variant
│   └── README.md                        # Roles, owner confirmation, validation, MIT scope
├── docs/
│   ├── event-contract.md
│   ├── wave5b-enrollment-refresh.md
│   ├── INSTALL.md
│   ├── privacy.md
│   ├── provenance.md
│   ├── release-decision.md
│   └── verification.md
├── tests/
├── .github/workflows/validate.yaml      # Tests + HACS + hassfest CI
├── hacs.json
├── CHANGELOG.md
├── SECURITY.md
├── THIRD_PARTY_NOTICES.md
├── LICENSE
├── .gitignore
└── README.md
```

---

## Tóm tắt tiếng Việt

Đây là kho mã cho integration Home Assistant `tzm1026_manager` và component
ESPHome `tzm1026`. HACS chỉ cài thư mục `custom_components/tzm1026_manager/`;
component ESPHome và YAML mẫu phải cài thủ công. Không có YAML sản xuất chứa
secret trong kho — chỉ có bản tham khảo đã thay bằng `!secret`.

Trạng thái: 75/75 unit test offline đạt; cấu hình ESPHome 2026.9.1 đã qua
`esphome config` và compile trong build tạm (xem `docs/verification.md`). Người
dùng đã xác nhận cấu hình Wave 5C chạy tốt trên thiết bị/HAOS (không phải
quan sát trực tiếp). Bộ vỏ STL do chủ dự án thiết kế; chủ dự án xác nhận đã in
3D và lắp thành công (báo cáo của chủ dự án, không phải kiểm tra độc lập). Ba
file STL do chủ dự án tạo nằm trong phạm vi giấy phép MIT của dự án. Mã nguồn
và tài liệu thuộc dự án dùng giấy phép MIT (xem `LICENSE` và
`THIRD_PARTY_NOTICES.md`); các dependency bên thứ ba giữ giấy phép riêng. Kho
chưa có GitHub release/tag; có thể xem xét công bố source theo phạm vi MIT đã
ghi, trong khi việc phân phối firmware đã biên dịch cần được xem xét riêng. Xem
`docs/provenance.md` và `docs/release-decision.md`.
