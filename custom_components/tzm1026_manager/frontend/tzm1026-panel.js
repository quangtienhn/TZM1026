/* TZM1026 Fingerprint Manager - Home Assistant sidebar panel (vanilla web component, no build step). */

const TAB_DEFS = [
  ["control", "mdi:tune"],
  ["people", "mdi:account-multiple"],
  ["history", "mdi:history"],
  ["settings", "mdi:cog"],
];

/* Firmware status texts (tieng Viet, ESPHome tzm1026.cpp) chi dung de to sang
   trang thai arm. Giu doc lap voi chuoi hien thi UI de dich UI khong lam hong
   logic nhan dien arm. Khong thay doi protocol hay ma trang thai. */
const ARM_ALL_RE = /^Chờ xác nhận xóa toàn bộ/i;
const ARM_ANY_RE = /^Chờ xác nhận/i;

/* UI strings. Keys are stable identifiers; {name}-style placeholders are filled
   by t(). Entity IDs, services, WS types, data field values and firmware status
   texts are NOT in here and must stay untouched. */
const STRINGS = {
vi: {
  appTitle: "TZM1026 – Quản lý vân tay",
  deviceTitle: "{name} – Quản lý vân tay",
  menuTitle: "Menu",
  langAria: "Ngôn ngữ",
  langAuto: "Tự động (HA)",
  langVi: "Tiếng Việt",
  langEn: "English",
  tab_control: "Điều khiển",
  tab_people: "Người",
  tab_history: "Lịch sử",
  tab_settings: "Cài đặt",
  cardEnroll: "Đăng Ký Vân Tay (Enroll)",
  enrollStart: "Bắt đầu Enroll (Chạm 3 lần)",
  unusedId: "ID trống tiếp theo",
  unusedTitle: "Hỏi module ID trống tiếp theo",
  cancelOp: "Hủy thao tác (Cancel)",
  cardManage: "Cài Đặt & Quản Lý",
  autoMatch: "Tự động quét khi chạm",
  manualMatch: "Quét thủ công 1 lần",
  delIdLabel: "Nhập ID cần xóa",
  delStep1: "1. Đặt lệnh Xóa ID",
  delStep2: "2. XÁC NHẬN XÓA (Confirm)",
  delAll: "XÓA TOÀN BỘ (Nguy hiểm)",
  lockState: "Trạng thái khóa",
  lockOn: "Đang khóa",
  lockOff: "Bình thường",
  lockThreshold: "Số lần quét sai tối đa",
  lockThresholdHint: "Chạm sai quá số lần này là khóa",
  lockWindow: "Trong khoảng thời gian (giây)",
  lockWindowHint: "Đếm lần sai trong cửa sổ này",
  lockDuration: "Thời gian khóa (giây)",
  lockDurationHint: "Hết thời gian thì tự mở lại quét",
  enrollIdLabel: "ID đăng ký (0 = tự động)",
  enrollIdHint: "Tự về 0 sau mỗi lần đăng ký thành công",
  roleEnroll: "Enroll role",
  roleMatch: "Match role",
  roleDelete: "Delete role",
  pressBtn: "Nhấn",
  missingEntity: "Không tìm thấy entity trên thiết bị",
  chipModule: "Module",
  chipTouch: "Chạm",
  chipCount: "Số vân tay: {v}",
  chipLast: "ID gần nhất: {v}",
  refreshTitle: "Làm mới số lượng",
  cfgUnconfigured: "Chưa cấu hình panel: {err}. Vào Cài đặt → Thiết bị & dịch vụ → TZM1026 Fingerprint Manager.",
  cfgLoading: "Đang tải cấu hình…",
  readyOk: "Module sẵn sàng",
  readyBad: "Module chưa sẵn sàng / mất kết nối",
  errPrefix: "Lỗi: {msg}",
  needAdmin: "Mục này cần quyền admin.",
  loading: "Đang tải…",
  newPersonPh: "Tên người mới (vd: Quang)",
  addPerson: "Thêm người",
  peopleHead: "Người & vân tay",
  unmappedHead: "Vân tay lạ (chưa gán tên)",
  assignBtn: "Gán…",
  emptyPeople: "Chưa có ai. Nhập tên ở trên rồi bấm “Thêm người”, sau đó “Thêm vân tay” để đăng ký.",
  noPrints: "Chưa có vân tay nào",
  unassignTitle: "Bỏ gán ID này khỏi người này (không xóa trên module)",
  delPrintTitle: "Xóa vân tay này khỏi module…",
  idLabel: "ID {fid}",
  scansMeta: "{count} lần quét · gần nhất {time}",
  scansPersonMeta: "{count} lần quét · gần nhất: {time}",
  addPrint: "+ Thêm vân tay",
  assignExisting: "Gán ID có sẵn",
  renameBtn: "Đổi tên",
  delPersonBtn: "Xóa người",
  enrollingBanner: "Đang đăng ký — đặt ngón tay lên cảm biến theo hướng dẫn",
  cancelBtn: "Hủy",
  pickNew: "➕ Người mới…",
  newNamePh: "Tên người mới",
  assignOk: "Gán",
  assignToWho: "Gán ID {fid} cho ai?",
  ownerTitle: "ID {fid} đang thuộc “{owner}”",
  moveMsg: "Chuyển sang “{target}”?",
  moveOk: "Chuyển",
  notReady: "Module vân tay chưa sẵn sàng",
  enrollToast: "Đặt ngón tay của {name} lên cảm biến (3 lần)",
  armDelTitle: "Xóa vân tay ID {fid} khỏi module?",
  armDelMsg: "Sẽ chuyển sang tab Điều khiển — bấm “XÁC NHẬN XÓA” trong 15 giây để xóa thật.",
  continueOk: "Tiếp tục",
  noDeleteIdEntity: "Không tìm thấy entity TM1026 Delete ID",
  unassignConfirmTitle: "Bỏ gán ID {fid} khỏi “{name}”?",
  unassignConfirmMsg: "Vân tay vẫn còn trên module; nó sẽ thành ID lạ.",
  unassignOk: "Bỏ gán",
  delPersonTitle: "Xóa “{name}”?",
  delPersonMsg: "Chỉ xóa tên và phần gán ID. Vân tay vẫn còn trên module; các lần quét cũ sẽ hiện là ID lạ.",
  delOk: "Xóa",
  promptAssignTitle: "Gán ID cho “{name}”",
  fingerIdLabel: "ID vân tay (1–65535)",
  renameTitle: "Đổi tên",
  newNameLabel: "Tên mới",
  saveOk: "Lưu",
  filterKind: "Loại",
  optAll: "Tất cả",
  optKnown: "Đã nhận diện (có tên)",
  optUnmapped: "ID lạ / chưa gán",
  optNoMatch: "Không khớp",
  optLockout: "Khóa dò vân tay",
  optEnrolled: "Đăng ký mới",
  filterDays: "Trong",
  opt24h: "24 giờ",
  opt7d: "7 ngày",
  opt30d: "30 ngày",
  opt90d: "90 ngày",
  filterLimit: "Hiện tối đa",
  clearHist: "Xóa lịch sử",
  clearHistTitle: "Xóa toàn bộ lịch sử quét?",
  clearHistMsg: "Không ảnh hưởng tới danh sách người và vân tay trên module.",
  statMatch: "Nhận diện 24h: {v}",
  statNoMatch: "Không khớp 24h: {v}",
  statUnmapped: "ID lạ: {v}",
  statLockout: "Khóa 7 ngày: {v}",
  statStored: "Đang lưu: {v} (giữ {days} ngày / tối đa {max})",
  noRecords: "Không có bản ghi nào theo bộ lọc này.",
  whoMatchNamed: "{name} · ID {fid}",
  whoMatchUnnamed: "ID {fid} (chưa gán tên)",
  badgeMatch: "Nhận diện",
  badgeUnknown: "ID lạ",
  whoEnrolledNamed: "Đăng ký ID {fid} cho {name}",
  whoEnrolledUnnamed: "Đăng ký ID {fid} (chưa gán tên)",
  badgeEnrolled: "Đăng ký mới",
  whoLockout: "Quét sai nhiều lần — thiết bị tự khóa",
  badgeLockout: "Khóa",
  whoNoMatch: "Không nhận diện được vân tay",
  badgeNoMatch: "Không khớp",
  lockoutHead: "Chống dò vân tay",
  lockoutNote: "Quét sai quá ngưỡng trong khoảng thời gian → thiết bị tự tắt quét và khóa. Gỡ khóa: bật lại “Tự động quét khi chạm” hoặc chờ hết thời gian khóa.",
  advHead: "Nâng cao (module)",
  advWarn: "Cấu hình đã kiểm chứng trên phần cứng: Enroll role = 1, Match role = 0. Đặt Enroll role = 0 sẽ tạo vân tay không bao giờ nhận diện được.",
  panelHistHead: "Panel & lịch sử",
  showSidebar: "Hiện trên sidebar",
  showSidebarHint: "Tắt thì panel vẫn mở được ở /tzm1026-manager",
  sidebarName: "Tên trên sidebar",
  adminOnly: "Chỉ admin được mở panel",
  adminOnlyHint: "Nên bật: panel có thể xóa toàn bộ vân tay",
  keepDays: "Giữ lịch sử quét (ngày)",
  keepDaysHint: "Bản ghi cũ hơn sẽ tự xóa",
  maxRec: "Số bản ghi tối đa",
  maxRecHint: "Vượt số này thì xóa bản ghi cũ nhất",
  espDevice: "Thiết bị ESPHome",
  rangeErr: "Giá trị phải từ {min} đến {max}",
  nameEmpty: "Tên không được để trống",
  allowNonAdminTitle: "Cho phép người không phải admin mở panel?",
  allowNonAdminMsg: "Họ sẽ thấy và bấm được các nút điều khiển (kể cả xóa). Dữ liệu người/lịch sử vẫn chỉ admin xem được.",
  allowOk: "Cho phép",
  switchDevTitle: "Đổi thiết bị vân tay?",
  switchDevMsg: "Integration sẽ tải lại. Danh sách người và lịch sử giữ nguyên.",
  switchOk: "Đổi",
  dlgCancel: "Hủy",
  toastNoEntity: "Không tìm thấy entity trên thiết bị",
  toastNeedId: "Nhập ID cần xóa trước khi đặt lệnh",
  toastBadId: "ID không hợp lệ ({min}–{max})",
  delAllTitle: "Xóa TOÀN BỘ vân tay trên module?",
  delAllMsg: "Hành động không thể hoàn tác. Sau khi tiếp tục, bấm “2. XÁC NHẬN XÓA” trong 15 giây để xóa thật. Quá 15 giây lệnh tự hết hạn; nút Hủy thao tác không gỡ trạng thái chờ này.",
  delAllOk: "Tiếp tục",
  delAllArmed: "Đã đặt lệnh xóa toàn bộ — bấm “2. XÁC NHẬN XÓA” trong 15 giây để xóa thật.",
},
en: {
  appTitle: "TZM1026 – Fingerprint manager",
  deviceTitle: "{name} – Fingerprint manager",
  menuTitle: "Menu",
  langAria: "Language",
  langAuto: "Auto (HA)",
  langVi: "Tiếng Việt",
  langEn: "English",
  tab_control: "Control",
  tab_people: "People",
  tab_history: "History",
  tab_settings: "Settings",
  cardEnroll: "Enroll Fingerprint",
  enrollStart: "Start enroll (touch 3 times)",
  unusedId: "Next free ID",
  unusedTitle: "Ask module for next free ID",
  cancelOp: "Cancel operation",
  cardManage: "Settings & Management",
  autoMatch: "Auto scan on touch",
  manualMatch: "Manual scan once",
  delIdLabel: "Enter ID to delete",
  delStep1: "1. Arm delete ID",
  delStep2: "2. CONFIRM DELETE",
  delAll: "DELETE ALL (Danger)",
  lockState: "Lock state",
  lockOn: "Locked",
  lockOff: "Normal",
  lockThreshold: "Max wrong scans",
  lockThresholdHint: "Exceeding this locks scanning",
  lockWindow: "Time window (seconds)",
  lockWindowHint: "Wrong scans counted in this window",
  lockDuration: "Lock duration (seconds)",
  lockDurationHint: "Scanning resumes after this time",
  enrollIdLabel: "Enroll ID (0 = automatic)",
  enrollIdHint: "Resets to 0 after each successful enroll",
  roleEnroll: "Enroll role",
  roleMatch: "Match role",
  roleDelete: "Delete role",
  pressBtn: "Press",
  missingEntity: "Entity not found on device",
  chipModule: "Module",
  chipTouch: "Touch",
  chipCount: "Prints: {v}",
  chipLast: "Last ID: {v}",
  refreshTitle: "Refresh count",
  cfgUnconfigured: "Panel not configured: {err}. Go to Settings → Devices & services → TZM1026 Fingerprint Manager.",
  cfgLoading: "Loading configuration…",
  readyOk: "Module ready",
  readyBad: "Module not ready / disconnected",
  errPrefix: "Error: {msg}",
  needAdmin: "Admin rights required.",
  loading: "Loading…",
  newPersonPh: "New person's name (e.g. Alex)",
  addPerson: "Add person",
  peopleHead: "People & fingerprints",
  unmappedHead: "Unknown prints (unassigned)",
  assignBtn: "Assign…",
  emptyPeople: "Nobody yet. Enter a name above, press “Add person”, then “Add fingerprint” to enroll.",
  noPrints: "No fingerprints yet",
  unassignTitle: "Unassign this ID from this person (kept on module)",
  delPrintTitle: "Delete this print from the module…",
  idLabel: "ID {fid}",
  scansMeta: "{count} scans · last {time}",
  scansPersonMeta: "{count} scans · last: {time}",
  addPrint: "+ Add fingerprint",
  assignExisting: "Assign existing ID",
  renameBtn: "Rename",
  delPersonBtn: "Delete person",
  enrollingBanner: "Enrolling — place the finger on the sensor as instructed",
  cancelBtn: "Cancel",
  pickNew: "➕ New person…",
  newNamePh: "New person's name",
  assignOk: "Assign",
  assignToWho: "Assign ID {fid} to whom?",
  ownerTitle: "ID {fid} belongs to “{owner}”",
  moveMsg: "Move to “{target}”?",
  moveOk: "Move",
  notReady: "Fingerprint module not ready",
  enrollToast: "Place {name}'s finger on the sensor (3 times)",
  armDelTitle: "Delete fingerprint ID {fid} from the module?",
  armDelMsg: "Switches to the Control tab — press “CONFIRM DELETE” within 15 seconds to really delete.",
  continueOk: "Continue",
  noDeleteIdEntity: "TM1026 Delete ID entity not found",
  unassignConfirmTitle: "Unassign ID {fid} from “{name}”?",
  unassignConfirmMsg: "The print stays on the module; it becomes an unknown ID.",
  unassignOk: "Unassign",
  delPersonTitle: "Delete “{name}”?",
  delPersonMsg: "Only removes the name and ID mapping. Prints stay on the module; old scans show as unknown IDs.",
  delOk: "Delete",
  promptAssignTitle: "Assign ID to “{name}”",
  fingerIdLabel: "Fingerprint ID (1–65535)",
  renameTitle: "Rename",
  newNameLabel: "New name",
  saveOk: "Save",
  filterKind: "Type",
  optAll: "All",
  optKnown: "Recognized (named)",
  optUnmapped: "Unknown / unassigned",
  optNoMatch: "No match",
  optLockout: "Lockout",
  optEnrolled: "New enrollments",
  filterDays: "Within",
  opt24h: "24 hours",
  opt7d: "7 days",
  opt30d: "30 days",
  opt90d: "90 days",
  filterLimit: "Show max",
  clearHist: "Clear history",
  clearHistTitle: "Clear all scan history?",
  clearHistMsg: "Does not affect people or prints on the module.",
  statMatch: "Recognized 24h: {v}",
  statNoMatch: "No match 24h: {v}",
  statUnmapped: "Unknown IDs: {v}",
  statLockout: "Lockouts 7d: {v}",
  statStored: "Stored: {v} (keep {days} days / max {max})",
  noRecords: "No records match this filter.",
  whoMatchNamed: "{name} · ID {fid}",
  whoMatchUnnamed: "ID {fid} (unassigned)",
  badgeMatch: "Recognized",
  badgeUnknown: "Unknown",
  whoEnrolledNamed: "Enrolled ID {fid} for {name}",
  whoEnrolledUnnamed: "Enrolled ID {fid} (unassigned)",
  badgeEnrolled: "New enrollment",
  whoLockout: "Too many wrong scans — device locked itself",
  badgeLockout: "Locked",
  whoNoMatch: "Fingerprint not recognized",
  badgeNoMatch: "No match",
  lockoutHead: "Anti-probing",
  lockoutNote: "Too many wrong scans in the time window → the device stops scanning and locks. Unlock: re-enable “Auto scan on touch” or wait for the lock to expire.",
  advHead: "Advanced (module)",
  advWarn: "Hardware-verified configuration: Enroll role = 1, Match role = 0. Setting Enroll role = 0 creates prints that can never be recognized.",
  panelHistHead: "Panel & history",
  showSidebar: "Show in sidebar",
  showSidebarHint: "When off, the panel stays available at /tzm1026-manager",
  sidebarName: "Sidebar name",
  adminOnly: "Only admins may open the panel",
  adminOnlyHint: "Recommended: the panel can delete all fingerprints",
  keepDays: "Keep scan history (days)",
  keepDaysHint: "Older records are deleted automatically",
  maxRec: "Max records",
  maxRecHint: "Beyond this, oldest records are dropped",
  espDevice: "ESPHome device",
  rangeErr: "Value must be from {min} to {max}",
  nameEmpty: "Name must not be empty",
  allowNonAdminTitle: "Allow non-admins to open the panel?",
  allowNonAdminMsg: "They will see and can press the control buttons (including delete). People/history data stays admin-only.",
  allowOk: "Allow",
  switchDevTitle: "Switch fingerprint device?",
  switchDevMsg: "The integration will reload. People and history are kept.",
  switchOk: "Switch",
  dlgCancel: "Cancel",
  toastNoEntity: "Entity not found on device",
  toastNeedId: "Enter the ID to delete first",
  toastBadId: "Invalid ID ({min}–{max})",
  delAllTitle: "Delete ALL fingerprints on the module?",
  delAllMsg: "This cannot be undone. After continuing, press “2. CONFIRM DELETE” within 15 seconds to really delete. After 15 seconds the command expires; Cancel does not clear the armed state.",
  delAllOk: "Continue",
  delAllArmed: "Delete-all armed — press “2. CONFIRM DELETE” within 15 seconds to really delete.",
},
};
const KIND_LABEL = { match: "Nhận diện", no_match: "Không khớp", lockout: "Khóa dò vân tay", enrolled: "Đăng ký mới" };
const MISSING = new Set(["unknown", "unavailable", "", undefined, null]);

const CSS = `
:host {
  display: block; min-height: 100%; box-sizing: border-box;
  background: var(--primary-background-color);
  color: var(--primary-text-color);
  font-family: var(--ha-font-family-body, var(--paper-font-body1_-_font-family, Roboto, sans-serif));
}
* { box-sizing: border-box; }
.toolbar {
  position: sticky; top: 0; z-index: 3; display: flex; align-items: center; gap: 8px;
  height: 56px; padding: 0 12px;
  background: var(--app-header-background-color, var(--primary-color));
  color: var(--app-header-text-color, var(--text-primary-color));
}
.toolbar .title { font-size: 20px; font-weight: 500; flex: 1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.menu { display: none; border: 0; background: transparent; color: inherit; width: 40px; height: 40px; border-radius: 50%; cursor: pointer; align-items: center; justify-content: center; }
.menu:hover { background: color-mix(in srgb, var(--primary-text-color) 14%, transparent); }
:host([narrow]) .menu { display: inline-flex; }
.content { display: grid; gap: 16px; padding: 16px; max-width: 1100px; margin: 0 auto; grid-template-columns: repeat(auto-fit, minmax(min(100%, 340px), 1fr)); align-items: start; }
ha-card { display: block; }
.span-all { grid-column: 1 / -1; }
.card-head { display: flex; align-items: center; gap: 12px; padding: 16px 16px 8px; font-size: 22px; font-weight: 400; }
.card-head ha-icon { --mdc-icon-size: 32px; color: var(--primary-color); }
.rows { padding: 0 0 8px; }
.row { display: grid; grid-template-columns: 40px 1fr auto; align-items: center; gap: 12px; min-height: 54px; padding: 4px 16px; }
.row ha-icon { --mdc-icon-size: 24px; color: var(--state-icon-color, var(--primary-text-color)); justify-self: center; }
.row .label { font-size: 15px; line-height: 1.25; }
.row .hint { display: none; font-size: 11px; color: var(--secondary-text-color); }
.row.missing { opacity: .45; }
.row.missing .hint { display: block; }
.row .right { display: flex; align-items: center; gap: 4px; justify-content: flex-end; }
.value { font-size: 15px; font-variant-numeric: tabular-nums; padding: 0 6px; }
hr { border: 0; border-top: 1px solid var(--divider-color); margin: 4px 16px; }
button.btn {
  font: inherit; font-weight: 500; font-size: 14px; letter-spacing: .02em; cursor: pointer;
  color: var(--primary-color); background: transparent; border: 0; border-radius: 10px; padding: 8px 14px; min-width: 64px;
  transition: background .15s;
}
button.btn:hover:not(:disabled) { background: color-mix(in srgb, currentColor 14%, transparent); }
button.btn:disabled { opacity: .4; cursor: default; }
button.btn.danger { color: var(--error-color, #db4437); }
button.btn.primary { background: color-mix(in srgb, var(--primary-color) 16%, transparent); }
button.btn.armed { animation: pulse 1s ease-in-out infinite; background: color-mix(in srgb, var(--error-color, #db4437) 22%, transparent); }
@keyframes pulse { 50% { box-shadow: 0 0 0 5px color-mix(in srgb, var(--error-color, #db4437) 30%, transparent); } }
button.icon-btn { border: 0; background: transparent; color: var(--secondary-text-color); cursor: pointer; width: 34px; height: 34px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; }
button.icon-btn ha-icon, .row .right ha-icon { --mdc-icon-size: 20px; color: inherit; }
button.icon-btn:hover:not(:disabled) { background: color-mix(in srgb, var(--primary-text-color) 12%, transparent); }
button.icon-btn:disabled { opacity: .4; }
input.num {
  width: 96px; padding: 10px 8px; text-align: center; font: inherit; color: inherit;
  background: color-mix(in srgb, var(--primary-text-color) 7%, transparent);
  border: 0; border-bottom: 2px solid var(--secondary-text-color); border-radius: 10px 10px 0 0; outline: none;
}
input.num:focus { border-bottom-color: var(--primary-color); }
input.num:disabled { opacity: .4; }
.toggle { position: relative; width: 52px; height: 32px; border-radius: 16px; border: 2px solid var(--switch-unchecked-color, var(--secondary-text-color)); background: var(--switch-unchecked-track-color, transparent); cursor: pointer; padding: 0; transition: background .15s, border-color .15s; }
.toggle::after { content: ""; position: absolute; top: 4px; left: 4px; width: 20px; height: 20px; border-radius: 50%; background: var(--switch-unchecked-button-color, var(--switch-unchecked-color, var(--secondary-text-color))); transition: transform .15s, background .15s; }
.toggle.on { border-color: var(--switch-checked-color, var(--primary-color)); background: var(--switch-checked-track-color, var(--switch-checked-color, var(--primary-color))); }
.toggle.on::after { transform: translateX(20px); background: var(--switch-checked-button-color, var(--switch-checked-color, var(--primary-color))); }
.toggle:disabled { opacity: .4; cursor: default; }
/* status strip */
.status { padding: 14px 16px; display: grid; gap: 10px; }
.status-main { display: flex; align-items: center; gap: 12px; }
.status-main ha-icon { --mdc-icon-size: 30px; color: var(--secondary-text-color); }
.status-main.ok ha-icon { color: var(--success-color, #43a047); }
.status-main.bad ha-icon { color: var(--error-color, #db4437); }
.status-text { font-size: 18px; font-weight: 500; line-height: 1.3; overflow-wrap: anywhere; }
.status-sub { font-size: 12px; color: var(--secondary-text-color); }
.error-text { color: var(--error-color, #db4437); font-size: 13px; overflow-wrap: anywhere; }
.chips { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
.chip { display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px; border-radius: 999px; font-size: 13px; background: color-mix(in srgb, var(--primary-text-color) 8%, transparent); }
.chip.on { background: color-mix(in srgb, var(--success-color, #43a047) 25%, transparent); }
.chip .icon-btn { width: 24px; height: 24px; margin-right: -6px; }
.notice { padding: 16px; line-height: 1.5; }

/* tabs + views */
.tabs { position: sticky; top: 56px; z-index: 2; display: flex; gap: 4px; padding: 0 8px; overflow-x: auto;
  background: var(--app-header-background-color, var(--primary-color)); color: var(--app-header-text-color, var(--text-primary-color)); }
.tab { font: inherit; font-size: 14px; font-weight: 500; color: inherit; opacity: .75; background: transparent; border: 0; border-bottom: 3px solid transparent;
  padding: 10px 14px; cursor: pointer; display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; }
.tab ha-icon { --mdc-icon-size: 18px; }
.tab.active { opacity: 1; border-bottom-color: currentColor; }
.inner { display: grid; gap: 16px; grid-template-columns: repeat(auto-fit, minmax(min(100%, 340px), 1fr)); align-items: start; }
.sub { font-size: 12px; color: var(--secondary-text-color); }
.note { margin: 0 16px 8px; font-size: 13px; color: var(--secondary-text-color); line-height: 1.4; }
.note.warn { padding: 8px 12px; border-radius: 12px; color: var(--primary-text-color); background: color-mix(in srgb, var(--warning-color) 22%, transparent); }
.value.bad { color: var(--error-color); font-weight: 500; }
input.txt { width: 180px; max-width: 100%; font: inherit; color: inherit; padding: 10px 12px; border-radius: 10px; border: 1px solid var(--divider-color); background: transparent; }
.view { display: none; }
.view.active { display: grid; }
.person-head { display: flex; align-items: center; gap: 12px; padding: 14px 16px 6px; }
.person-head ha-icon { --mdc-icon-size: 30px; color: var(--primary-color); }
.person-name { font-size: 20px; font-weight: 500; flex: 1; overflow-wrap: anywhere; }
.person-meta { font-size: 12px; color: var(--secondary-text-color); padding: 0 16px; }
.chips-row { display: flex; flex-wrap: wrap; gap: 8px; padding: 10px 16px; min-height: 44px; align-items: center; }
.idchip { display: inline-flex; align-items: center; gap: 2px; padding: 2px 4px 2px 12px; border-radius: 999px; font-size: 14px; background: color-mix(in srgb, var(--primary-color) 18%, transparent); }
.idchip button { border: 0; background: transparent; color: inherit; cursor: pointer; width: 26px; height: 26px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; opacity: .75; padding: 0; }
.idchip button:hover { opacity: 1; background: color-mix(in srgb, var(--primary-text-color) 14%, transparent); }
.idchip ha-icon { --mdc-icon-size: 16px; }
.empty { color: var(--secondary-text-color); font-size: 14px; }
.actions { display: flex; flex-wrap: wrap; gap: 2px; padding: 0 8px 10px; }
.banner { margin: 4px 16px 10px; padding: 10px 12px; border-radius: 12px; font-size: 14px; display: flex; align-items: center; gap: 10px;
  background: color-mix(in srgb, var(--warning-color, #f5a623) 22%, transparent); }
.banner .grow { flex: 1; }
.add-row { display: flex; gap: 8px; padding: 8px 16px 16px; align-items: center; }
.add-row input, dialog input, dialog select, .filters select {
  font: inherit; color: inherit; padding: 10px 12px; border-radius: 10px; border: 1px solid var(--divider-color);
  background: color-mix(in srgb, var(--primary-text-color) 6%, transparent); min-width: 0; }
.add-row input { flex: 1; }
.rec { display: grid; grid-template-columns: 112px 1fr auto; gap: 10px; align-items: center; padding: 8px 16px; font-size: 14px; border-top: 1px solid var(--divider-color, color-mix(in srgb, var(--primary-text-color) 14%, transparent)); }
.rec .t { color: var(--secondary-text-color); font-size: 12px; font-variant-numeric: tabular-nums; }
.rec .who { overflow-wrap: anywhere; }
.badge { font-size: 11px; padding: 2px 8px; border-radius: 999px; background: color-mix(in srgb, var(--primary-text-color) 10%, transparent); white-space: nowrap; }
.badge.ok { background: color-mix(in srgb, var(--success-color, #43a047) 28%, transparent); }
.badge.warn { background: color-mix(in srgb, var(--warning-color, #f5a623) 32%, transparent); }
.badge.bad { background: color-mix(in srgb, var(--error-color, #db4437) 28%, transparent); }
.filters { display: flex; flex-wrap: wrap; gap: 8px; padding: 12px 16px; align-items: center; }
.filters label { font-size: 12px; color: var(--secondary-text-color); display: flex; flex-direction: column; gap: 2px; }
dialog { border: 0; border-radius: var(--ha-dialog-border-radius, 28px); padding: 20px; max-width: min(92vw, 420px); width: 100%;
  background: var(--ha-dialog-surface-background, var(--mdc-theme-surface, var(--card-background-color))); color: var(--primary-text-color); box-shadow: var(--ha-card-box-shadow, 0 8px 32px color-mix(in srgb, var(--primary-text-color) 28%, transparent)); }
dialog::backdrop { background: var(--mdc-dialog-scrim-color, color-mix(in srgb, var(--primary-text-color) 45%, transparent)); }
dialog h3 { margin: 0 0 12px; font-size: 18px; font-weight: 500; }
dialog p { margin: 0 0 12px; font-size: 14px; line-height: 1.4; }
dialog .field { display: grid; gap: 8px; margin-bottom: 12px; }
dialog .field input, dialog .field select { width: 100%; }
dialog .btns { display: flex; justify-content: flex-end; gap: 8px; }
@media (max-width: 480px) { .rec { grid-template-columns: 1fr auto; } .rec .t { grid-column: 1 / -1; } }
.langsel { font: inherit; font-size: 13px; color: inherit; background: transparent; border: 1px solid currentColor;
  border-radius: 8px; padding: 4px 6px; max-width: 132px; flex: none; }
.langsel option { color: initial; }
`;

function h(tag, attrs = {}, ...children) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === false || v === null || v === undefined) continue;
    if (k === "class") el.className = v;
    else if (k === "text") el.textContent = v;
    else el.setAttribute(k, v === true ? "" : v);
  }
  for (const c of children) if (c) el.append(c);
  return el;
}
const icon = (name, extra = {}) => h("ha-icon", { icon: name, ...extra });
const setText = (el, txt) => { if (el && el.textContent !== txt) el.textContent = txt; };
const fmtNum = (s) => { const n = Number(s); return Number.isFinite(n) ? String(Math.round(n * 1000) / 1000) : s; };

class TZM1026ManagerPanel extends HTMLElement {
  constructor() {
    super();
    this._hass = null;
    this._cfg = null;
    this._cfgError = null;
    this._rows = [];
    this._inputs = {};
    this._lastStates = null;
    this._data = null;
    this._dataError = null;
    this._settings = null;
    this._settingsError = null;
    this._unsub = null;
    this._pendingUntil = 0;
    this._tab = this._lsGet("tab", "control");
    this._effLang = "vi";
    this._flt = { kind: "all", days: 7, limit: 100, ...JSON.parse(this._lsGet("flt", "{}") || "{}") };
    this.attachShadow({ mode: "open" });
  }

  connectedCallback() {
    if (!this._built) this._build();
    this._loadConfig();
    this._startData();
  }

  disconnectedCallback() {
    this._stopData();
  }

  _lsGet(k, d) { try { return localStorage.getItem("tzm1026_" + k) ?? d; } catch (_) { return d; } }
  _lsSet(k, v) { try { localStorage.setItem("tzm1026_" + k, v); } catch (_) { /* ignore */ } }

  set hass(hass) {
    this._hass = hass;
    if (!this._built) return;
    const el = this._effLangCalc();
    if (el !== this._effLang) { this._effLang = el; this._rebuildUi(); return; }
    this._update();
  }
  set narrow(v) { v ? this.setAttribute("narrow", "") : this.removeAttribute("narrow"); }
  set panel(_) {}
  set route(_) {}

  /* ---------- config ---------- */
  async _loadConfig() {
    if (!this._hass) { setTimeout(() => this._loadConfig(), 200); return; }
    try {
      this._cfg = await this._hass.callWS({ type: "tzm1026_manager/get_config" });
      this._cfgError = null;
    } catch (e) {
      this._cfg = null;
      this._cfgError = (e && e.message) || String(e);
    }
    this._lastStates = null;
    this._update();
  }

  _eid(key) { return this._cfg && this._cfg.entities ? this._cfg.entities[key] : undefined; }
  _st(key) { const e = this._eid(key); return e && this._hass ? this._hass.states[e] : undefined; }

  /* Trạng thái chờ xác nhận xóa ở firmware (đọc chuỗi status gốc, chỉ để tô
     sáng UI). So khớp bằng chuỗi gốc độc lập với ngôn ngữ hiển thị nên dịch
     UI không làm hỏng logic này. Không thay đổi protocol hay mã trạng thái. */
  _armedKind() {
    const st = (this._st("status") || {}).state || "";
    if (ARM_ALL_RE.test(st)) return "all";
    if (ARM_ANY_RE.test(st)) return "single";
    return null;
  }

  /* ---------- language (auto = Home Assistant, override in panel) ---------- */
  _langPref() {
    try {
      const v = localStorage.getItem("tzm1026_lang");
      return v === "vi" || v === "en" || v === "auto" ? v : "auto";
    } catch (_) { return "auto"; }
  }
  _effLangCalc() {
    const p = this._langPref();
    if (p === "vi" || p === "en") return p;
    try {
      const l = String((this._hass && (this._hass.language || (this._hass.locale && this._hass.locale.language))) || "");
      if (l.toLowerCase().startsWith("vi")) return "vi";
    } catch (_) { /* ignore */ }
    return this._hass ? "en" : "vi";
  }
  t(key, vars) {
    const lang = this._effLang || "vi";
    let s = (STRINGS[lang] && STRINGS[lang][key]) ?? STRINGS.en[key] ?? STRINGS.vi[key] ?? key;
    if (vars) for (const [k, v] of Object.entries(vars)) s = s.split("{" + k + "}").join(String(v));
    return s;
  }
  _rebuildUi() {
    // If a confirm dialog is open (e.g. user switched language mid-confirm),
    // close it first. Its onclose resolves the pending _confirm() with the
    // current result (null = cancel), never as OK, and exactly once.
    if (this._dlg && this._dlg.open) this._dlg.close();
    this._rows = [];
    this._inputs = {};
    this._tabs = {};
    this.shadowRoot.replaceChildren();
    this._built = false;
    this._build();
    this._renderPeople();
    this._renderHistory();
    this._renderSettings();
    this._lastStates = null;
    this._update();
  }
  _tabList() { return TAB_DEFS.map(([id, ic]) => [id, this.t("tab_" + id), ic]); }
  _cards() {
    return [
      {
        title: this.t("cardEnroll"),
        icon: "mdi:plus-thick",
        rows: [
          { kind: "button", key: "enroll", label: this.t("enrollStart"), icon: "mdi:fingerprint", primary: true },
          {
            kind: "sensor", key: "unused_id", label: this.t("unusedId"), icon: "mdi:identifier",
            action: { key: "get_unused", icon: "mdi:refresh", title: this.t("unusedTitle") },
          },
          { kind: "button", key: "cancel", label: this.t("cancelOp"), icon: "mdi:cancel" },
        ],
      },
      {
        title: this.t("cardManage"),
        icon: "mdi:cog",
        rows: [
          { kind: "switch", key: "auto_match", label: this.t("autoMatch"), icon: "mdi:autorenew" },
          { kind: "button", key: "match", label: this.t("manualMatch"), icon: "mdi:account-search" },
          { kind: "divider" },
          { kind: "number", key: "delete_id", label: this.t("delIdLabel"), icon: "mdi:ray-vertex" },
          { kind: "button", key: "delete", label: this.t("delStep1"), icon: "mdi:delete", needsNumber: "delete_id" },
          { kind: "button", key: "confirm_delete", label: this.t("delStep2"), icon: "mdi:check-decagram", danger: true, armable: true },
          { kind: "divider" },
          { kind: "button", key: "delete_all", label: this.t("delAll"), icon: "mdi:delete-forever", danger: true },
        ],
      },
    ];
  }
  _lockRows() {
    return [
      { kind: "binary", key: "lockout", label: this.t("lockState"), icon: "mdi:lock-alert", onText: this.t("lockOn"), offText: this.t("lockOff") },
      { kind: "number", key: "lock_threshold", label: this.t("lockThreshold"), icon: "mdi:counter", hint: this.t("lockThresholdHint") },
      { kind: "number", key: "lock_window", label: this.t("lockWindow"), icon: "mdi:timer-outline", hint: this.t("lockWindowHint") },
      { kind: "number", key: "lock_duration", label: this.t("lockDuration"), icon: "mdi:timer-lock-outline", hint: this.t("lockDurationHint") },
    ];
  }
  _advRows() {
    return [
      { kind: "number", key: "enroll_id", label: this.t("enrollIdLabel"), icon: "mdi:identifier", hint: this.t("enrollIdHint") },
      { kind: "number", key: "enroll_role", label: this.t("roleEnroll"), icon: "mdi:account-key" },
      { kind: "number", key: "match_role", label: this.t("roleMatch"), icon: "mdi:account-key" },
      { kind: "number", key: "delete_role", label: this.t("roleDelete"), icon: "mdi:account-key" },
    ];
  }

  /* ---------- build ---------- */
  _build() {
    this._built = true;
    const root = this.shadowRoot;
    root.append(h("style", { text: CSS }));

    const menu = h("button", { class: "menu", title: this.t("menuTitle") });
    menu.append(icon("mdi:menu"));
    menu.addEventListener("click", () =>
      this.dispatchEvent(new CustomEvent("hass-toggle-menu", { bubbles: true, composed: true })));
    this._title = h("div", { class: "title", text: this.t("appTitle") });
    this._langSel = h("select", { class: "langsel", "aria-label": this.t("langAria") });
    for (const v of ["auto", "vi", "en"]) this._langSel.append(h("option", { value: v, text: this.t("lang" + v[0].toUpperCase() + v.slice(1)) }));
    this._langSel.value = this._langPref();
    this._langSel.addEventListener("change", () => {
      try { localStorage.setItem("tzm1026_lang", this._langSel.value); } catch (_) { /* ignore */ }
      this._effLang = this._effLangCalc();
      this._rebuildUi();
    });
    root.append(h("div", { class: "toolbar" }, menu, this._title, this._langSel));

    this._tabs = {};
    const tabs = h("div", { class: "tabs" });
    for (const [id, label, ic] of this._tabList()) {
      const b = h("button", { class: "tab" }, icon(ic), h("span", { text: label }));
      b.addEventListener("click", () => this._setTab(id));
      this._tabs[id] = b;
      tabs.append(b);
    }
    root.append(tabs);

    this._content = h("div", { class: "content view" });
    root.append(this._content);
    this._buildExtraViews();

    // status strip
    this._statusIcon = icon("mdi:fingerprint");
    this._statusText = h("div", { class: "status-text", text: "…" });
    this._statusSub = h("div", { class: "status-sub" });
    this._errorText = h("div", { class: "error-text" });
    this._errorText.style.display = "none";
    this._chipReady = h("span", { class: "chip" }, icon("mdi:power-plug", { style: "--mdc-icon-size:16px" }), h("span", { text: this.t("chipModule") }));
    this._chipTouch = h("span", { class: "chip" }, icon("mdi:hand-back-right", { style: "--mdc-icon-size:16px" }), h("span", { text: this.t("chipTouch") }));
    this._chipCount = h("span", { class: "chip" }, icon("mdi:counter", { style: "--mdc-icon-size:16px" }), h("span", { class: "v", text: this.t("chipCount", { v: "—" }) }));
    this._refreshBtn = h("button", { class: "icon-btn", title: this.t("refreshTitle") }, icon("mdi:refresh", { style: "--mdc-icon-size:16px" }));
    this._refreshBtn.addEventListener("click", () => this._pressKey("refresh", this._refreshBtn));
    this._chipCount.append(this._refreshBtn);
    this._chipLast = h("span", { class: "chip" }, icon("mdi:identifier", { style: "--mdc-icon-size:16px" }), h("span", { class: "v", text: this.t("chipLast", { v: "—" }) }));
    const statusMain = h("div", { class: "status-main" }, this._statusIcon, h("div", {}, this._statusText, this._statusSub));
    this._statusMain = statusMain;
    this._statusCard = h("ha-card", { class: "span-all" },
      h("div", { class: "status" }, statusMain, this._errorText,
        h("div", { class: "chips" }, this._chipReady, this._chipTouch, this._chipCount, this._chipLast)));
    this._content.append(this._statusCard);

    this._notice = h("ha-card", { class: "span-all" }, h("div", { class: "notice" }));
    this._notice.style.display = "none";
    this._content.append(this._notice);

    for (const card of this._cards()) {
      const rows = h("div", { class: "rows" });
      for (const spec of card.rows) rows.append(this._buildRow(spec));
      this._content.append(h("ha-card", {},
        h("div", { class: "card-head" }, icon(card.icon), h("span", { text: card.title })),
        rows));
    }
    this._setTab(this._tab || "control");
  }

  _buildRow(spec) {
    if (spec.kind === "divider") return h("hr");
    const hint = h("div", { class: "hint", text: this.t("missingEntity") });
    const iconEl = icon(spec.icon);
    const right = h("div", { class: "right" });
    const row = h("div", { class: "row" }, iconEl, h("div", {}, h("div", { class: "label", text: spec.label }), spec.hint ? h("div", { class: "sub", text: spec.hint }) : null, hint), right);
    const r = { spec, row, update: () => {} };

    if (spec.kind === "button") {
      const btn = h("button", { class: "btn" + (spec.danger ? " danger" : "") + (spec.primary ? " primary" : ""), text: this.t("pressBtn") });
      btn.addEventListener("click", () => this._press(spec, btn));
      right.append(btn);
      r.update = () => {
        const st = this._st(spec.key);
        btn.disabled = !st || st.state === "unavailable" || !!btn._busy;
        if (spec.armable) {
          btn.classList.toggle("armed", this._armedKind() !== null);
        } else if (spec.key === "delete_all") {
          btn.classList.toggle("armed", this._armedKind() === "all");
        }
        row.classList.toggle("missing", !this._eid(spec.key));
      };
    } else if (spec.kind === "switch") {
      const tg = h("button", { class: "toggle", role: "switch" });
      tg.addEventListener("click", () => {
        const st = this._st(spec.key);
        if (!st) return;
        this._call("switch", st.state === "on" ? "turn_off" : "turn_on", { entity_id: this._eid(spec.key) });
      });
      right.append(tg);
      r.update = () => {
        const st = this._st(spec.key);
        tg.classList.toggle("on", !!st && st.state === "on");
        tg.setAttribute("aria-checked", st && st.state === "on" ? "true" : "false");
        tg.disabled = !st || st.state === "unavailable";
        row.classList.toggle("missing", !this._eid(spec.key));
      };
    } else if (spec.kind === "sensor") {
      const val = h("span", { class: "value", text: "—" });
      right.append(val);
      if (spec.action) {
        const ab = h("button", { class: "icon-btn", title: spec.action.title }, icon(spec.action.icon));
        ab.addEventListener("click", () => this._pressKey(spec.action.key, ab));
        right.append(ab);
        r.actionBtn = ab;
      }
      r.update = () => {
        const st = this._st(spec.key);
        setText(val, !st || MISSING.has(st.state) ? "—" : fmtNum(st.state));
        if (r.actionBtn) {
          const a = this._st(spec.action.key);
          r.actionBtn.disabled = !a || a.state === "unavailable";
        }
        row.classList.toggle("missing", !this._eid(spec.key));
      };
    } else if (spec.kind === "number") {
      const inp = h("input", { class: "num", type: "number", inputmode: "numeric", placeholder: "—" });
      inp.addEventListener("change", () => this._commitNumber(spec.key));
      inp.addEventListener("keydown", (e) => { if (e.key === "Enter") inp.blur(); });
      this._inputs[spec.key] = inp;
      right.append(inp);
      r.update = () => {
        const st = this._st(spec.key);
        inp.disabled = !st || st.state === "unavailable";
        if (st) {
          const a = st.attributes || {};
          if (a.min !== undefined) inp.min = a.min;
          if (a.max !== undefined) inp.max = a.max;
          inp.step = a.step !== undefined ? a.step : 1;
        }
        if (this.shadowRoot.activeElement !== inp) {
          const v = st && !MISSING.has(st.state) ? String(Math.round(Number(st.state))) : "";
          if (inp.value !== v) inp.value = v;
        }
        row.classList.toggle("missing", !this._eid(spec.key));
      };
    } else if (spec.kind === "binary") {
      const val = h("span", { class: "value", text: "—" });
      right.append(val);
      r.update = () => {
        const st = this._st(spec.key);
        const on = !!st && st.state === "on";
        setText(val, !st || MISSING.has(st.state) ? "—" : (on ? spec.onText : spec.offText));
        val.classList.toggle("bad", on);
        row.classList.toggle("missing", !this._eid(spec.key));
      };
    }
    this._rows.push(r);
    return row;
  }

  /* ====================== people / history (data from the integration) ====================== */
  _startData() {
    if (!this._hass) { setTimeout(() => this._startData(), 250); return; }
    if (this._unsub || this._subscribing) return;
    this._subscribing = true;
    this._loadData();
    const conn = this._hass.connection;
    if (conn && conn.subscribeMessage) {
      conn.subscribeMessage(() => this._loadData(), { type: "tzm1026_manager/subscribe" })
        .then((unsub) => {
          this._subscribing = false;
          if (this.isConnected) this._unsub = unsub; else unsub();
        })
        .catch(() => { this._subscribing = false; });
    } else {
      this._subscribing = false;
    }
    clearInterval(this._timer);
    this._timer = setInterval(() => this._tick(), 1000);
  }

  _stopData() {
    if (this._unsub) { try { this._unsub(); } catch (_) { /* ignore */ } this._unsub = null; }
    clearInterval(this._timer);
    this._timer = null;
    this._subscribing = false;
  }

  async _loadData() {
    if (!this._hass) return;
    try {
      this._data = await this._hass.callWS({ type: "tzm1026_manager/get_data" });
      this._dataError = null;
      this._pendingUntil = this._data.pending ? Date.now() + this._data.pending.seconds_left * 1000 : 0;
    } catch (e) {
      this._data = null;
      this._dataError = e && e.code === "unauthorized" ? this.t("needAdmin") : (e && e.message) || String(e);
      this._pendingUntil = 0;
    }
    this._renderPeople();
    this._renderHistory();
  }

  _tick() {
    if (!this._pendingUntil) return;
    const left = Math.max(0, Math.round((this._pendingUntil - Date.now()) / 1000));
    for (const el of this.shadowRoot.querySelectorAll(".countdown")) setText(el, `${left}s`);
    if (left === 0) { this._pendingUntil = 0; this._loadData(); }
  }

  async _ws(type, payload = {}) {
    try {
      const res = await this._hass.callWS({ type: `tzm1026_manager/${type}`, ...payload });
      this._loadData();
      return res === undefined ? null : res;
    } catch (e) {
      this._toast((e && e.message) || String(e));
      return undefined; // undefined == failed
    }
  }

  _setTab(id) {
    this._tab = TAB_DEFS.some((t) => t[0] === id) ? id : "control";
    this._lsSet("tab", this._tab);
    const views = { control: this._content, people: this._viewPeople, history: this._viewHistory, settings: this._viewSettings };
    if (id === "settings" && this._hass) this._loadSettings();
    for (const [k, el] of Object.entries(views)) if (el) el.classList.toggle("active", k === this._tab);
    for (const [k, b] of Object.entries(this._tabs || {})) b.classList.toggle("active", k === this._tab);
  }

  _fmtTime(ts) {
    if (!ts) return "—";
    const d = new Date(ts), p = (n) => String(n).padStart(2, "0");
    return `${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())} ${p(d.getDate())}/${p(d.getMonth() + 1)}`;
  }

  _buildExtraViews() {
    // ---- people view
    this._viewPeople = h("div", { class: "content view" });
    const nameInp = h("input", { type: "text", placeholder: this.t("newPersonPh"), maxlength: "60" });
    const addBtn = h("button", { class: "btn primary", text: this.t("addPerson") });
    const doAdd = async () => {
      const name = nameInp.value.trim();
      if (!name) return;
      if ((await this._ws("person_add", { name })) !== undefined) nameInp.value = "";
    };
    addBtn.addEventListener("click", doAdd);
    nameInp.addEventListener("keydown", (e) => { if (e.key === "Enter") doAdd(); });
    this._viewPeople.append(h("ha-card", { class: "span-all" },
      h("div", { class: "card-head" }, icon("mdi:account-plus"), h("span", { text: this.t("peopleHead") })),
      h("div", { class: "add-row" }, nameInp, addBtn)));
    this._unmappedCard = h("ha-card", { class: "span-all" });
    this._unmappedCard.style.display = "none";
    this._viewPeople.append(this._unmappedCard);
    this._peopleList = h("div", { class: "inner span-all" });
    this._viewPeople.append(this._peopleList);

    // ---- history view
    this._viewHistory = h("div", { class: "content view" });
    this._statsCard = h("ha-card", { class: "span-all" }, h("div", { class: "status" }, this._statsChips = h("div", { class: "chips" })));
    const mkSel = (key, label, opts) => {
      const sel = h("select");
      for (const [v, t] of opts) sel.append(h("option", { value: String(v), text: t }));
      sel.value = String(this._flt[key]);
      sel.addEventListener("change", () => {
        this._flt[key] = key === "kind" ? sel.value : Number(sel.value);
        this._lsSet("flt", JSON.stringify(this._flt));
        this._renderHistory();
      });
      return h("label", {}, h("span", { text: label }), sel);
    };
    const clearBtn = h("button", { class: "btn danger", text: this.t("clearHist") });
    clearBtn.addEventListener("click", async () => {
      if (await this._confirm({ title: this.t("clearHistTitle"), message: this.t("clearHistMsg"), ok: this.t("delOk"), danger: true })) {
        await this._ws("records_clear");
      }
    });
    this._historyList = h("div", { class: "rows" });
    this._viewHistory.append(
      this._statsCard,
      h("ha-card", { class: "span-all" },
        h("div", { class: "filters" },
          mkSel("kind", this.t("filterKind"), [["all", this.t("optAll")], ["known", this.t("optKnown")], ["unmapped", this.t("optUnmapped")], ["no_match", this.t("optNoMatch")], ["lockout", this.t("optLockout")], ["enrolled", this.t("optEnrolled")]]),
          mkSel("days", this.t("filterDays"), [[1, this.t("opt24h")], [7, this.t("opt7d")], [30, this.t("opt30d")], [90, this.t("opt90d")], [0, this.t("optAll")]]),
          mkSel("limit", this.t("filterLimit"), [[50, "50"], [100, "100"], [200, "200"], [500, "500"]]),
          h("span", { style: "flex:1" }), clearBtn),
        this._historyList));
    this._buildSettingsView();
    this._renderSettings();
    this._root_append_views();

    // ---- shared dialog
    this._dlg = h("dialog");
    this.shadowRoot.append(this._dlg);
  }

  _root_append_views() {
    this.shadowRoot.append(this._viewPeople, this._viewHistory, this._viewSettings);
  }

  /* ---- dialogs ---- */
  _openDialog({ title, message, fields = [], ok = "OK", danger = false, collect = () => true }) {
    return new Promise((resolve) => {
      const dlg = this._dlg;
      dlg.replaceChildren();
      const form = h("form", { method: "dialog" });
      form.append(h("h3", { text: title }));
      if (message) form.append(h("p", { text: message }));
      if (fields.length) form.append(h("div", { class: "field" }, ...fields));
      const cancel = h("button", { class: "btn", type: "button", text: this.t("dlgCancel") });
      const okb = h("button", { class: "btn primary" + (danger ? " danger" : ""), type: "submit", text: ok });
      form.append(h("div", { class: "btns" }, cancel, okb));
      let result = null;
      cancel.addEventListener("click", () => dlg.close());
      form.addEventListener("submit", (e) => {
        e.preventDefault();
        const v = collect();
        if (v === undefined) return; // validation failed, stay open
        result = v;
        dlg.close();
      });
      dlg.onclose = () => resolve(result);
      dlg.append(form);
      dlg.showModal();
      const first = dlg.querySelector("input, select");
      if (first) first.focus();
    });
  }

  async _confirm({ title, message, ok = "OK", danger = false }) {
    return (await this._openDialog({ title, message, ok, danger })) === true;
  }

  async _prompt({ title, label, value = "", type = "text", ok }) {
    const inp = h("input", { type, value, placeholder: label, "aria-label": label });
    return this._openDialog({
      title, fields: [inp], ok: ok || this.t("saveOk"),
      collect: () => (inp.value.trim() === "" ? undefined : inp.value.trim()),
    });
  }

  /** Pick an existing person or create a new one. Resolves {person_id} | {new_name} | null. */
  _pickPerson(title) {
    const people = (this._data && this._data.people) || [];
    const sel = h("select");
    for (const p of people) sel.append(h("option", { value: p.id, text: p.name }));
    sel.append(h("option", { value: "__new__", text: this.t("pickNew") }));
    const nameInp = h("input", { type: "text", placeholder: this.t("newNamePh"), maxlength: "60" });
    const sync = () => { nameInp.style.display = sel.value === "__new__" ? "" : "none"; };
    sel.addEventListener("change", sync);
    if (!people.length) sel.value = "__new__";
    sync();
    return this._openDialog({
      title, fields: [sel, nameInp], ok: this.t("assignOk"),
      collect: () => {
        if (sel.value !== "__new__") return { person_id: sel.value };
        return nameInp.value.trim() ? { new_name: nameInp.value.trim() } : undefined;
      },
    });
  }

  /* ---- people actions ---- */
  async _assignToPicked(fid) {
    const pick = await this._pickPerson(this.t("assignToWho", { fid }));
    if (!pick) return;
    if (pick.new_name) await this._ws("person_add", { name: pick.new_name, ids: [fid] });
    else await this._assignId(fid, pick.person_id);
  }

  async _assignId(fid, personId) {
    const owner = ((this._data && this._data.people) || []).find((p) => p.ids.includes(Number(fid)) && p.id !== personId);
    const target = ((this._data && this._data.people) || []).find((p) => p.id === personId);
    if (owner && !(await this._confirm({ title: this.t("ownerTitle", { fid, owner: owner.name }), message: this.t("moveMsg", { target: target ? target.name : "" }), ok: this.t("moveOk") }))) return;
    await this._ws("id_assign", { finger_id: Number(fid), person_id: personId });
  }

  async _enroll(p) {
    const ready = this._st("ready");
    if (ready && ready.state === "off") { this._toast(this.t("notReady")); return; }
    const ok = await this._ws("enroll_start", { person_id: p.id });
    if (ok !== undefined) this._toast(this.t("enrollToast", { name: p.name }));
  }

  async _armDelete(fid) {
    if (!(await this._confirm({
      title: this.t("armDelTitle", { fid }),
      message: this.t("armDelMsg"), ok: this.t("continueOk"), danger: true,
    }))) return;
    const inp = this._inputs.delete_id;
    if (!inp) { this._toast(this.t("noDeleteIdEntity")); return; }
    inp.value = String(fid);
    if (!(await this._commitNumber("delete_id", true))) return;
    await this._pressKey("delete");
    this._setTab("control");
  }

  _renderPeople() {
    if (!this._peopleList) return;
    const d = this._data;
    this._peopleList.replaceChildren();
    this._unmappedCard.replaceChildren();
    this._unmappedCard.style.display = "none";
    if (!d) {
      this._peopleList.append(h("ha-card", {}, h("div", { class: "notice", text: this._dataError || this.t("loading") })));
      return;
    }
    if (d.unmapped.length) {
      this._unmappedCard.style.display = "";
      this._unmappedCard.append(h("div", { class: "card-head" }, icon("mdi:account-question"), h("span", { text: this.t("unmappedHead") })));
      const rows = h("div", { class: "rows" });
      for (const u of d.unmapped) {
        const b = h("button", { class: "btn", text: this.t("assignBtn") });
        b.addEventListener("click", () => this._assignToPicked(u.finger_id));
        rows.append(h("div", { class: "row" }, icon("mdi:fingerprint-off"),
          h("div", {}, h("div", { class: "label", text: this.t("idLabel", { fid: u.finger_id }) }),
            h("div", { class: "hint", style: "display:block", text: this.t("scansMeta", { count: u.count, time: this._fmtTime(u.last) }) })),
          h("div", { class: "right" }, b)));
      }
      this._unmappedCard.append(rows);
    }
    if (!d.people.length) {
      this._peopleList.append(h("ha-card", {}, h("div", { class: "notice empty", text: this.t("emptyPeople") })));
    }
    for (const p of d.people) this._peopleList.append(this._personCard(p, d.pending));
  }

  _personCard(p, pending) {
    const isPending = !!pending && pending.person_id === p.id;
    const chips = h("div", { class: "chips-row" });
    if (!p.ids.length) chips.append(h("span", { class: "empty", text: this.t("noPrints") }));
    for (const fid of p.ids) {
      const unassign = h("button", { title: this.t("unassignTitle") }, icon("mdi:close"));
      unassign.addEventListener("click", async () => {
        if (await this._confirm({ title: this.t("unassignConfirmTitle", { fid, name: p.name }), message: this.t("unassignConfirmMsg"), ok: this.t("unassignOk") })) {
          await this._ws("id_assign", { finger_id: fid, person_id: null });
        }
      });
      const del = h("button", { title: this.t("delPrintTitle") }, icon("mdi:trash-can-outline"));
      del.addEventListener("click", () => this._armDelete(fid));
      chips.append(h("span", { class: "idchip" }, h("span", { text: this.t("idLabel", { fid }) }), unassign, del));
    }

    const btn = (text, fn, cls = "") => { const b = h("button", { class: "btn " + cls, text }); b.addEventListener("click", fn); return b; };
    const actions = h("div", { class: "actions" },
      btn(this.t("addPrint"), () => this._enroll(p), "primary"),
      btn(this.t("assignExisting"), async () => {
        const v = await this._prompt({ title: this.t("promptAssignTitle", { name: p.name }), label: this.t("fingerIdLabel"), type: "number", ok: this.t("assignOk") });
        if (v) await this._assignId(Number(v), p.id);
      }),
      btn(this.t("renameBtn"), async () => {
        const v = await this._prompt({ title: this.t("renameTitle"), label: this.t("newNameLabel"), value: p.name });
        if (v && v !== p.name) await this._ws("person_rename", { person_id: p.id, name: v });
      }),
      btn(this.t("delPersonBtn"), async () => {
        if (await this._confirm({ title: this.t("delPersonTitle", { name: p.name }), message: this.t("delPersonMsg"), ok: this.t("delOk"), danger: true })) {
          await this._ws("person_delete", { person_id: p.id });
        }
      }, "danger"));

    const card = h("ha-card", {},
      h("div", { class: "person-head" }, icon("mdi:account"), h("div", { class: "person-name", text: p.name })),
      h("div", { class: "person-meta", text: this.t("scansPersonMeta", { count: p.count, time: this._fmtTime(p.last) }) }));
    if (isPending) {
      const cancel = h("button", { class: "btn", text: this.t("cancelBtn") });
      cancel.addEventListener("click", () => this._ws("enroll_cancel"));
      const st = this._st("status");
      card.append(h("div", { class: "banner" }, icon("mdi:fingerprint"),
        h("div", { class: "grow" }, h("div", { text: this.t("enrollingBanner") }),
          h("small", { class: "pend-status", text: st && !MISSING.has(st.state) ? st.state : "" })),
        h("span", { class: "countdown", text: `${pending.seconds_left}s` }), cancel));
    }
    card.append(chips, actions);
    return card;
  }

  _renderHistory() {
    if (!this._historyList) return;
    const d = this._data;
    this._statsChips.replaceChildren();
    this._historyList.replaceChildren();
    if (!d) {
      this._historyList.append(h("div", { class: "notice", text: this._dataError || this.t("loading") }));
      return;
    }
    const s = d.stats;
    const chip = (ic, text, cls = "") => h("span", { class: "chip " + cls }, icon(ic, { style: "--mdc-icon-size:16px" }), h("span", { text }));
    this._statsChips.append(
      chip("mdi:account-check", this.t("statMatch", { v: s.match_24h }), s.match_24h ? "on" : ""),
      chip("mdi:fingerprint-off", this.t("statNoMatch", { v: s.no_match_24h })),
      chip("mdi:account-question", this.t("statUnmapped", { v: s.unmapped_ids })),
      chip("mdi:lock-alert", this.t("statLockout", { v: s.lockout_7d })),
      chip("mdi:history", this.t("statStored", { v: s.total, days: d.settings.retention_days, max: d.settings.max_records })));

    const f = this._flt;
    const cutoff = f.days ? Date.now() - f.days * 86400000 : 0;
    const want = (r) => {
      if (r.ts < cutoff) return false;
      switch (f.kind) {
        case "known": return r.kind === "match" && !!r.name;
        case "unmapped": return (r.kind === "match" || r.kind === "enrolled") && r.finger_id != null && !r.name;
        case "all": return true;
        default: return r.kind === f.kind;
      }
    };
    const rows = d.records.filter(want).slice(0, f.limit);
    if (!rows.length) { this._historyList.append(h("div", { class: "notice empty", text: this.t("noRecords") })); return; }

    for (const r of rows) {
      let who, badge, cls;
      if (r.kind === "match") {
        who = r.name ? this.t("whoMatchNamed", { name: r.name, fid: r.finger_id }) : this.t("whoMatchUnnamed", { fid: r.finger_id });
        [badge, cls] = r.name ? [this.t("badgeMatch"), "ok"] : [this.t("badgeUnknown"), "warn"];
      } else if (r.kind === "enrolled") {
        who = r.name ? this.t("whoEnrolledNamed", { fid: r.finger_id, name: r.name }) : this.t("whoEnrolledUnnamed", { fid: r.finger_id });
        [badge, cls] = r.name ? [this.t("badgeEnrolled"), "ok"] : [this.t("badgeEnrolled"), "warn"];
      } else if (r.kind === "lockout") {
        who = this.t("whoLockout"); [badge, cls] = [this.t("badgeLockout"), "bad"];
      } else {
        who = this.t("whoNoMatch"); [badge, cls] = [this.t("badgeNoMatch"), "bad"];
      }
      const right = h("div", { class: "right" }, h("span", { class: "badge " + cls, text: badge }));
      if ((r.kind === "match" || r.kind === "enrolled") && !r.name && r.finger_id != null) {
        const b = h("button", { class: "btn", text: this.t("assignBtn") });
        b.addEventListener("click", () => this._assignToPicked(r.finger_id));
        right.prepend(b);
      }
      this._historyList.append(h("div", { class: "rec" }, h("div", { class: "t", text: this._fmtTime(r.ts) }), h("div", { class: "who", text: who }), right));
    }
  }

  /* ====================== settings tab ====================== */
  _buildSettingsView() {
    this._viewSettings = h("div", { class: "content view" });

    // (A) panel + history settings: rebuilt from this._settings
    this._panelSettingsCard = h("ha-card", { class: "span-all" });
    this._viewSettings.append(this._panelSettingsCard);

    // (B) lockout settings = entities of the device
    const lockRows = h("div", { class: "rows" });
    for (const spec of this._lockRows()) lockRows.append(this._buildRow(spec));
    this._viewSettings.append(h("ha-card", {},
      h("div", { class: "card-head" }, icon("mdi:shield-lock"), h("span", { text: this.t("lockoutHead") })),
      h("div", { class: "note", text: this.t("lockoutNote") }),
      lockRows));

    // (C) advanced module params = entities of the device
    const advRows = h("div", { class: "rows" });
    for (const spec of this._advRows()) advRows.append(this._buildRow(spec));
    this._viewSettings.append(h("ha-card", {},
      h("div", { class: "card-head" }, icon("mdi:tune-variant"), h("span", { text: this.t("advHead") })),
      h("div", { class: "note warn", text: this.t("advWarn") }),
      advRows));
  }

  async _loadSettings() {
    if (!this._hass) return;
    try {
      this._settings = await this._hass.callWS({ type: "tzm1026_manager/get_settings" });
      this._settingsError = null;
    } catch (e) {
      this._settings = null;
      this._settingsError = e && e.code === "unauthorized" ? this.t("needAdmin") : (e && e.message) || String(e);
    }
    this._renderSettings();
  }

  async _saveSetting(patch) {
    const res = await this._ws("set_settings", patch);
    if (res) this._settings = res;
    this._renderSettings(); // on failure this reverts the inputs to the stored values
  }

  _renderSettings() {
    const card = this._panelSettingsCard;
    if (!card) return;
    card.replaceChildren();
    card.append(h("div", { class: "card-head" }, icon("mdi:cog"), h("span", { text: this.t("panelHistHead") })));
    const s = this._settings;
    if (!s) {
      card.append(h("div", { class: "notice", text: this._settingsError || this.t("loading") }));
      return;
    }
    const rows = h("div", { class: "rows" });
    const row = (ic, label, hint, ctrl) => h("div", { class: "row" }, icon(ic),
      h("div", {}, h("div", { class: "label", text: label }), hint ? h("div", { class: "sub", text: hint }) : null),
      h("div", { class: "right" }, ctrl));
    const toggle = (on, onChange) => {
      const t = h("button", { class: "toggle" + (on ? " on" : ""), role: "switch", "aria-checked": on ? "true" : "false" });
      t.addEventListener("click", () => onChange(!on));
      return t;
    };
    const numInput = (val, min, max, step, onCommit) => {
      const i = h("input", { class: "num", type: "number", inputmode: "numeric", min: String(min), max: String(max), step: String(step) });
      i.value = String(val);
      i.addEventListener("change", () => {
        const v = Number(i.value);
        if (!Number.isInteger(v) || v < min || v > max) { this._toast(this.t("rangeErr", { min, max })); i.value = String(val); return; }
        if (v !== val) onCommit(v);
      });
      i.addEventListener("keydown", (e) => { if (e.key === "Enter") i.blur(); });
      return i;
    };

    rows.append(row("mdi:menu", this.t("showSidebar"), this.t("showSidebarHint"), toggle(s.show_in_sidebar, (v) => this._saveSetting({ show_in_sidebar: v }))));

    const title = h("input", { class: "txt", type: "text", maxlength: "30", "aria-label": this.t("sidebarName") });
    title.value = s.sidebar_title;
    title.addEventListener("change", () => {
      const v = title.value.trim();
      if (!v) { this._toast(this.t("nameEmpty")); this._renderSettings(); return; }
      if (v !== s.sidebar_title) this._saveSetting({ sidebar_title: v });
    });
    title.addEventListener("keydown", (e) => { if (e.key === "Enter") title.blur(); });
    rows.append(row("mdi:form-textbox", this.t("sidebarName"), null, title));

    rows.append(row("mdi:shield-account", this.t("adminOnly"), this.t("adminOnlyHint"), toggle(s.require_admin, async (v) => {
      if (!v && !(await this._confirm({ title: this.t("allowNonAdminTitle"), message: this.t("allowNonAdminMsg"), ok: this.t("allowOk"), danger: true }))) { this._renderSettings(); return; }
      this._saveSetting({ require_admin: v });
    })));

    rows.append(row("mdi:history", this.t("keepDays"), this.t("keepDaysHint"), numInput(s.retention_days, 1, 3650, 1, (v) => this._saveSetting({ retention_days: v }))));
    rows.append(row("mdi:counter", this.t("maxRec"), this.t("maxRecHint"), numInput(s.max_records, 100, 5000, 100, (v) => this._saveSetting({ max_records: v }))));

    const devs = s.devices || [];
    if (devs.length > 1) {
      const sel = h("select", { "aria-label": this.t("espDevice") });
      for (const d of devs) sel.append(h("option", { value: d.id, text: d.name }));
      sel.value = s.device_id;
      sel.addEventListener("change", async () => {
        if (await this._confirm({ title: this.t("switchDevTitle"), message: this.t("switchDevMsg"), ok: this.t("switchOk") })) this._saveSetting({ device_id: sel.value });
        else this._renderSettings();
      });
      rows.append(row("mdi:chip", this.t("espDevice"), null, sel));
    } else if (devs.length === 1) {
      rows.append(row("mdi:chip", this.t("espDevice"), null, h("span", { class: "value", text: devs[0].name })));
    }
    card.append(rows);
  }

  /* ---------- actions ---------- */
  _toast(message) {
    this.dispatchEvent(new CustomEvent("hass-notification", { detail: { message }, bubbles: true, composed: true }));
  }

  async _call(domain, service, data) {
    try {
      await this._hass.callService(domain, service, data);
      return true;
    } catch (e) {
      this._toast(this.t("errPrefix", { msg: (e && e.message) || e }));
      return false;
    }
  }

  _busy(btn, ms = 700) {
    btn._busy = true;
    btn.disabled = true;
    setTimeout(() => { btn._busy = false; this._lastStates = null; this._update(); }, ms);
  }

  async _pressKey(key, btn) {
    const eid = this._eid(key);
    if (!eid) { this._toast(this.t("toastNoEntity")); return false; }
    if (btn) this._busy(btn);
    return this._call("button", "press", { entity_id: eid });
  }

  async _press(spec, btn) {
    if (spec.needsNumber && !(await this._commitNumber(spec.needsNumber, true))) return;
    if (spec.key === "delete_all") {
      const ok = await this._confirm({
        title: this.t("delAllTitle"),
        message: this.t("delAllMsg"),
        ok: this.t("delAllOk"),
        danger: true,
      });
      if (!ok) return;
    }
    const pressed = await this._pressKey(spec.key, btn);
    if (spec.key === "delete_all" && pressed) this._toast(this.t("delAllArmed"));
  }

  /** Write the number input to HA if valid. Returns true when the entity holds a valid value. */
  async _commitNumber(key, required = false) {
    const inp = this._inputs[key];
    const eid = this._eid(key);
    if (!inp || !eid) return false;
    const raw = inp.value.trim();
    if (raw === "") {
      if (required) this._toast(this.t("toastNeedId"));
      return false;
    }
    const v = Number(raw);
    const st = this._st(key);
    const a = (st && st.attributes) || {};
    if (!Number.isInteger(v) || (a.min !== undefined && v < a.min) || (a.max !== undefined && v > a.max)) {
      this._toast(this.t("toastBadId", { min: a.min ?? "", max: a.max ?? "" }));
      return false;
    }
    if (!st || Number(st.state) !== v) {
      return this._call("number", "set_value", { entity_id: eid, value: v });
    }
    return true;
  }

  /* ---------- render state ---------- */
  _update() {
    if (!this._built || !this._hass) return;

    // Skip when none of our entities changed (HA pushes hass on every state change in the system).
    const ids = this._cfg && this._cfg.entities ? Object.values(this._cfg.entities) : [];
    const cur = ids.map((e) => this._hass.states[e]);
    if (this._lastStates && cur.length === this._lastStates.length && cur.every((s, i) => s === this._lastStates[i])) return;
    this._lastStates = cur;

    if (this._cfgError || !this._cfg) {
      this._notice.style.display = "";
      this._notice.firstChild.textContent = this._cfgError
        ? this.t("cfgUnconfigured", { err: this._cfgError })
        : this.t("cfgLoading");
    } else {
      this._notice.style.display = "none";
    }

    if (this._cfg && this._cfg.device_name) setText(this._title, this.t("deviceTitle", { name: this._cfg.device_name }));

    const ready = this._st("ready");
    const touch = this._st("touch");
    const status = this._st("status");
    const error = this._st("error");
    const count = this._st("count");
    const last = this._st("last_id");

    const isReady = !!ready && ready.state === "on";
    this._statusMain.className = "status-main " + (!ready ? "" : isReady ? "ok" : "bad");
    this._statusIcon.setAttribute("icon", !ready ? "mdi:fingerprint" : isReady ? "mdi:fingerprint" : "mdi:fingerprint-off");
    setText(this._statusText, status && !MISSING.has(status.state) ? status.state : "—");
    setText(this._statusSub, ready ? (isReady ? this.t("readyOk") : this.t("readyBad")) : "");
    const err = error && !MISSING.has(error.state) ? error.state : "";
    setText(this._errorText, err ? this.t("errPrefix", { msg: err }) : "");
    this._errorText.style.display = err ? "" : "none";
    this._chipReady.classList.toggle("on", isReady);
    this._chipTouch.classList.toggle("on", !!touch && touch.state === "on");
    setText(this._chipCount.querySelector(".v"), this.t("chipCount", { v: count && !MISSING.has(count.state) ? fmtNum(count.state) : "—" }));
    setText(this._chipLast.querySelector(".v"), this.t("chipLast", { v: last && !MISSING.has(last.state) ? fmtNum(last.state) : "—" }));
    const rf = this._st("refresh");
    this._refreshBtn.disabled = !rf || rf.state === "unavailable" || !!this._refreshBtn._busy;

    const stTxt = status && !MISSING.has(status.state) ? status.state : "";
    for (const el of this.shadowRoot.querySelectorAll(".pend-status")) setText(el, stTxt);

    for (const r of this._rows) r.update();
  }
}

if (!customElements.get("tzm1026-manager-panel")) {
  customElements.define("tzm1026-manager-panel", TZM1026ManagerPanel);
}
