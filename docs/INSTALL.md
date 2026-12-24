# TZM1026 — Cài đặt, nâng cấp và rollback

Tài liệu này dành cho bản repository (không phải gói ZIP phát hành). Cấu trúc:

- `custom_components/tzm1026_manager/` — integration Home Assistant (HACS cài).
- `esphome/components/tzm1026/` — component ESPHome (cài thủ công).
- `esphome/examples/` — YAML mẫu, không phải cấu hình sản xuất.
- `device-config/tzm1026-v1-reference.yaml` — YAML tham khảo, secret đã thay
  bằng `!secret`.

> Trạng thái: 75/75 unit test offline đạt. Cấu hình ESPHome tham khảo và ví dụ
> cơ bản đã qua `esphome config` và compile với ESPHome 2026.9.1 trong build
> tạm. HACS/hassfest chạy trong CI (workflow `Validate`); cài đặt qua HACS
> vẫn cần repo public mới test được. Người dùng đã xác nhận cấu hình Wave 5C chạy
> tốt trên thiết bị/HAOS; đây là kết quả do người dùng báo cáo, không phải quan
> sát trực tiếp của repo. Bộ vỏ STL do chủ dự án thiết kế; chủ dự án xác nhận
> đã in 3D và lắp thành công (báo cáo của chủ dự án, không phải kiểm tra độc
> lập). Ba file STL nằm trong phạm vi giấy phép MIT của dự án.

## 1. Backup trước khi thay

1. Trên HAOS: Settings → System → Backups → Create backup, tải về máy.
2. Sao lưu `<config>/custom_components/tzm1026_manager/` (nếu đã cài).
3. Sao lưu thư mục `components/tzm1026/` mà ESPHome đang dùng.
4. Sao lưu YAML thiết bị đang chạy (`tzm1026-v1.yaml` hoặc tên tương ứng).
5. Ghi lại version HA, version ESPHome và board đang chạy tốt.

## 2. Cài integration bằng HACS

1. HACS → Integrations → ⋮ → Custom repositories.
2. Thêm `https://github.com/quangtienhn/TZM1026`, category **Integration**.
3. Cài **TZM1026 Fingerprint Manager**.
4. Restart Home Assistant.
5. Settings → Devices & services → Add integration → **TZM1026 Fingerprint
   Manager**.

HACS chỉ cài `custom_components/tzm1026_manager/`. Không cài component ESPHome,
examples hoặc reference YAML.

Lưu ý: tài liệu HACS ghi rõ **chỉ repo GitHub public** mới hoạt động với
HACS, nên chỉ test cài qua HACS được khi repo đã public. Brand asset có tại
`custom_components/tzm1026_manager/brand/icon.png` (256×256) và
`icon@2x.png` (512×512). Workflow `Validate` trên GitHub Actions chạy unit
test, HACS action và hassfest; xem badge trong README để biết kết quả hiện
tại, đừng mặc định là đã đạt.

## 3. Cài integration thủ công

1. Dừng automation đang dùng panel (nếu có).
2. Xóa nội dung `<config>/custom_components/tzm1026_manager/`, chép toàn bộ
   `custom_components/tzm1026_manager/` từ repo vào.
3. Không chép `esphome/`, `device-config/`, `docs/`, `tests/` vào HAOS.
4. Restart Home Assistant, đọc log lỗi.
5. Mở panel sidebar, kiểm tra 4 tab và ngôn ngữ VI/EN.

## 4. Cài component ESPHome

1. Xác định `external_components.path` trong YAML đang chạy (ví dụ
   `components`).
2. Sao lưu thư mục đó, rồi chép `esphome/components/tzm1026/` vào đúng vị trí
   `components/tzm1026/`.
3. Giữ nguyên UART/baud/checksum của cấu hình đang chạy.
4. Chưa flash ở bước này. Thay source khác với compile/flash firmware mới.

## 5. Bật forwarding enrollment event

Trong YAML thiết bị, `on_enroll_success` cần gửi event cho manager (giữ beep/log
nếu đang có):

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

Không thêm `device_id` nếu không biết chắc device registry ID. Không đổi UART,
baud, checksum, timeout, retry hoặc lockout.

## 6. Dùng YAML tham khảo

`device-config/tzm1026-v1-reference.yaml` dựa trên cấu hình sản xuất nhưng:

- mật khẩu OTA/AP đã thay bằng `!secret ota_password` / `!secret ap_password`;
- `wifi_password`, `wifi_ssid`, `api_encryption_key` giữ dạng `!secret`;
- `external_components.path` trỏ `../esphome/components` theo layout repo.

Trước khi dùng, chỉnh `external_components.path` về đúng thư mục `components/`
trên HAOS và khai báo đủ 5 secret trong `secrets.yaml`:

`wifi_ssid`, `wifi_password`, `api_encryption_key`, `ota_password`,
`ap_password`.

Không copy YAML tham khảo mà không đọc header và không kiểm tra pin/board.

## 7. Rollback

1. Xóa thư mục đã thay, chép lại bản backup tương ứng.
2. Khôi phục YAML thiết bị đã sao lưu.
3. Restart Home Assistant (integration).
4. Chỉ compile-flash lại firmware cũ nếu đã thực sự flash bản mới và gặp lỗi.

## 8. Kiểm chứng

- Unit test offline: `python -B -m unittest discover -s tests -t .` → 75/75.
- `esphome config` với ESPHome 2026.9.1: **PASS** cho reference và ví dụ cơ bản
  (sau khi sửa pin C3 trong ví dụ).
- ESPHome compile: **PASS** cho reference và ví dụ cơ bản trong build tạm;
  chi tiết artifact/usage ở `docs/verification.md`.
- Case STL: cấu trúc binary, triangle count, vertex hữu hạn, mesh kín/manifold
  **PASS**; chủ dự án xác nhận đã in 3D và lắp thành công (báo cáo của
  chủ dự án, không phải kiểm tra độc lập). Ba file STL nằm trong phạm vi giấy
  phép MIT của dự án.
- HACS/hassfest: chạy trong CI (workflow `Validate`); cài đặt qua HACS cần repo public.
- Hardware/HAOS: **người dùng xác nhận PASS** cho Wave 5C.

Xem `docs/verification.md` để biết các phần chưa xác minh độc lập.
