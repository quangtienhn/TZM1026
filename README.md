# TZM1026 Fingerprint Manager

Home Assistant custom integration for TZM1026 fingerprint modules, plus the
ESPHome component that talks to the module over UART.

> **Status: pre-release / private repository.** The repository is not ready
> for public release. Provenance and licensing are documented in
> [docs/provenance.md](docs/provenance.md); project-owned code and
> documentation are MIT-licensed (see [LICENSE](LICENSE)). Third-party
> dependencies keep their own licenses.
>
> The Wave 5C configuration was flashed by the user and reported working in
> HAOS (enrollment, record/assignment, panel refresh, event/status dedupe).
> That is a **user-reported hardware result**, not an independent observation
> by this repository's tooling. ESPHome compilation was **not** run while
> preparing this repository. See `docs/verification.md`.

## What is in this repository

| Path | Purpose |
|---|---|
| `custom_components/tzm1026_manager/` | Home Assistant integration; this is the only directory HACS installs |
| `esphome/components/tzm1026/` | ESPHome external component (manual install, separate from HACS) |
| `esphome/examples/` | Example ESPHome YAML (not production config) |
| `device-config/tzm1026-v1-reference.yaml` | Sanitized reference device YAML; secrets are `!secret` references |
| `docs/` | Event contract, enrollment-refresh decision, install/verification notes |
| `tests/` | Stdlib-only offline regression tests |

The production device YAML (`tzm1026-v1.yaml`) is **not** part of this
repository because it contains device-specific settings and local secrets.
Only the sanitized reference is included.

## HACS installation (integration only)

Once the repository exists at `https://github.com/quangtienhn/TZM1026`:

1. HACS → Integrations → ⋮ → Custom repositories.
2. Add `https://github.com/quangtienhn/TZM1026` with category **Integration**.
3. Install **TZM1026 Fingerprint Manager**.
4. Restart Home Assistant.
5. Settings → Devices & services → Add integration → **TZM1026 Fingerprint
   Manager**.

HACS installs only `custom_components/tzm1026_manager/`. It does **not**
install the ESPHome component, the examples, or the reference YAML.

Private-repository note: HACS documentation states that only **public**
GitHub repositories work with HACS. This repository is being prepared as
private, so HACS installation testing will require a public test copy or a
different distribution method. Do not change repository visibility without
explicit approval. A brand asset (`brand/icon.png`) is also still required by
HACS publish requirements; none is provided yet.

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
ESP-IDF. That target was **not compiled** while preparing this repository.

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

Expected: **62 tests pass**. The suite needs no Home Assistant, ESPHome,
hardware, or network.

## Verification and limitations

- Offline unit tests: **62/62 pass**.
- ESPHome compile: **NOT RUN** in this repository preparation.
- HACS/hassfest validation: **NOT RUN**.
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

## Licensing / provenance

Project-owned code and documentation in this repository are licensed under
the MIT License; see [LICENSE](LICENSE). This does not relicense third-party
dependencies, ESPHome runtime code, or any material not owned by the project.

The provenance evidence, the unresolved `ACK_*` name-level question, and the
limits of the audit are documented in [docs/provenance.md](docs/provenance.md).
The repository remains pre-release and private; no public-release claim is
made.

## Repository layout

```text
.
├── custom_components/tzm1026_manager/   # HACS-installed integration only
├── esphome/
│   ├── components/tzm1026/              # ESPHome component (manual)
│   └── examples/                        # Example YAML
├── device-config/
│   └── tzm1026-v1-reference.yaml        # Sanitized reference only
├── docs/
│   ├── event-contract.md
│   ├── wave5b-enrollment-refresh.md
│   ├── INSTALL.md
│   ├── provenance.md
│   └── verification.md
├── tests/
├── hacs.json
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

Trạng thái: 62/62 unit test offline đạt; chưa compile ESPHome từ kho này;
người dùng đã xác nhận cấu hình Wave 5C chạy tốt trên thiết bị/HAOS (không
phải quan sát trực tiếp). Mã nguồn và tài liệu thuộc dự án dùng giấy phép MIT
(xem `LICENSE`); các dependency bên thứ ba giữ giấy phép riêng. Kho vẫn ở
trạng thái pre-release/private; xem `docs/provenance.md`.
