#include "tzm1026.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <string>

#include "esphome/core/log.h"

namespace esphome {
namespace tzm1026 {

TZM1026Component::TZM1026Component() = default;

void TZM1026Component::setup() {
  if (this->touch_pin_ != nullptr) {
    // touch_pin_->setup() da ap dung dung mode (input/pullup/pulldown) khai
    // bao trong YAML - KHONG goi lai pin_mode() thu cong o day nua, tranh
    // cau hinh 2 lan chong nhau tren cung 1 chan.
    this->touch_pin_->setup();
    this->last_touch_ = this->is_touched_raw_();
    this->touch_candidate_ = this->last_touch_;
    this->touch_candidate_since_ = millis();
  }
  this->current_baud_rate_ = this->default_baud_rate_;
  this->publish_all_();
  this->start_handshake_();
}

void TZM1026Component::dump_config() {
  ESP_LOGCONFIG(TAG, "TZM1026 Fingerprint:");
  ESP_LOGCONFIG(TAG, "  UART baud: %u", static_cast<unsigned>(this->current_baud_rate_));
  ESP_LOGCONFIG(TAG, "  Default baud: %u (uart.baud_rate in YAML must match)", static_cast<unsigned>(this->default_baud_rate_));
  ESP_LOGCONFIG(TAG, "  Handshake timeout: %u ms", static_cast<unsigned>(this->handshake_timeout_));
  ESP_LOGCONFIG(TAG, "  Response timeout: %u ms", static_cast<unsigned>(this->response_timeout_));
  ESP_LOGCONFIG(TAG, "  Auto match: %s", YESNO(this->auto_match_));
  ESP_LOGCONFIG(TAG, "  Touch active high: %s", YESNO(this->touch_active_high_));
  if (this->touch_pin_ != nullptr) {
    LOG_PIN("  Touch pin: ", this->touch_pin_);
  }
}

bool TZM1026Component::is_touched_raw_() const {
  if (this->touch_pin_ == nullptr) return false;
  const bool raw = this->touch_pin_->digital_read();
  return this->touch_active_high_ ? raw : !raw;
}

// Gia tri DA DEBOUNCE - toan bo state machine (enroll/match/IDLE_WAIT_LIFT...)
// deu goi ham nay, khong bao gio doc pin truc tiep, de tranh nhieu ngan
// gay thay doi trang thai sai.
bool TZM1026Component::is_touched() const { return this->last_touch_; }

uint8_t TZM1026Component::checksum_(const uint8_t *data) {
  uint8_t c = 0;
  for (int i = 0; i < 5; i++) c ^= data[i];
  return c;
}

void TZM1026Component::send_frame_(uint8_t type, uint8_t p1, uint8_t p2, uint8_t p3) {
  uint8_t frame[8] = {0xF5, type, p1, p2, p3, 0x00, 0x00, 0xF5};
  frame[6] = this->checksum_(&frame[1]);
  while (this->available()) this->read();
  // Bo parser ve trang thai cho header moi: moi lenh gui di deu thay the
  // lenh truoc, nen byte do cua frame cu (neu con) khong duoc phep dinh vao
  // frame tra loi cua lenh moi. Moi lan cho phan hoi deu da co deadline
  // rieng (command_deadline_/operation_deadline_/handshake_deadline_) nen
  // reset o day khong lam mat timeout nao.
  this->rx_started_ = false;
  this->rx_index_ = 0;
  this->write_array(frame, sizeof(frame));
  this->flush();
}

bool TZM1026Component::read_response_(Response &response) {
  while (this->available()) {
    const uint8_t b = this->read();
    if (!this->rx_started_) {
      if (b == 0xF5) {
        this->rx_started_ = true;
        this->rx_index_ = 0;
        this->rx_buffer_[this->rx_index_++] = b;
      }
      continue;
    }

    this->rx_buffer_[this->rx_index_++] = b;
    if (this->rx_index_ < sizeof(this->rx_buffer_)) continue;

    this->rx_started_ = false;
    this->rx_index_ = 0;

    if (this->rx_buffer_[7] != 0xF5) {
      // Re-synchronise: a possible F5 at the last byte becomes a new header only
      // on the next byte; this is intentionally conservative.
      continue;
    }

    if (this->checksum_(&this->rx_buffer_[1]) != this->rx_buffer_[6]) {
      ESP_LOGW(TAG, "Invalid checksum in response");
      continue;
    }

    response.valid = true;
    response.type = this->rx_buffer_[1];
    response.user_id = (static_cast<uint16_t>(this->rx_buffer_[2]) << 8) | this->rx_buffer_[3];
    response.status = this->rx_buffer_[4];
    std::copy(std::begin(this->rx_buffer_), std::end(this->rx_buffer_), std::begin(response.raw));
    return true;
  }
  return false;
}

void TZM1026Component::start_handshake_() {
  this->state_ = State::BOOT_HANDSHAKE;
  this->ready_ = false;
  this->handshake_phase_ = 1;
  this->command_retries_ = 0;
  this->rx_started_ = false;
  this->rx_index_ = 0;
  this->send_frame_(static_cast<uint8_t>(Command::HANDSHAKE_FE), 0, 0, 0);
  this->handshake_deadline_ = millis() + std::max<uint32_t>(300, this->handshake_timeout_);
  this->publish_status_("Đang kết nối");
}

void TZM1026Component::handle_handshake_response_(const Response &response) {
  if (this->handshake_phase_ == 1) {
    this->handshake_phase_ = 2;
    while (this->available()) this->read();
    this->handshake_deadline_ = millis() + 5;
    return;
  }

  if (this->handshake_phase_ == 2 && response.type == static_cast<uint8_t>(Command::HANDSHAKE_FD)) {
    this->set_ready_(true);
    this->state_ = State::READY;
    this->publish_status_("Sẵn sàng");
    ESP_LOGI(TAG, "Handshake successful");
  }
}

void TZM1026Component::set_ready_(bool ready) {
  this->ready_ = ready;
  if (this->ready_sensor_ != nullptr) this->ready_sensor_->publish_state(ready);
}

void TZM1026Component::publish_status_(const char *status) {
  this->status_text_ = status ? status : "";
  if (this->status_text_sensor_ != nullptr) this->status_text_sensor_->publish_state(this->status_text_);
}

void TZM1026Component::publish_error_(const char *error) {
  this->error_text_ = error ? error : "";
  if (this->error_text_sensor_ != nullptr) this->error_text_sensor_->publish_state(this->error_text_);
}

void TZM1026Component::publish_all_() {
  if (this->touch_sensor_ != nullptr) this->touch_sensor_->publish_state(this->last_touch_);
  if (this->ready_sensor_ != nullptr) this->ready_sensor_->publish_state(this->ready_);
  if (this->count_sensor_ != nullptr) this->count_sensor_->publish_state(this->finger_count_);
  if (this->last_id_sensor_ != nullptr) this->last_id_sensor_->publish_state(this->last_id_);
  if (this->last_status_sensor_ != nullptr) this->last_status_sensor_->publish_state(this->last_status_);
  if (this->unused_id_sensor_ != nullptr) this->unused_id_sensor_->publish_state(this->unused_id_);
  if (this->baud_sensor_ != nullptr) this->baud_sensor_->publish_state(this->current_baud_rate_);
  if (this->role_sensor_ != nullptr && this->last_role_ != 0xFF) this->role_sensor_->publish_state(this->last_role_);
  if (this->status_text_sensor_ != nullptr) this->status_text_sensor_->publish_state(this->status_text_);
  if (this->error_text_sensor_ != nullptr) this->error_text_sensor_->publish_state(this->error_text_);
  if (this->auto_match_switch_ != nullptr) this->auto_match_switch_->publish_state(this->auto_match_);
}

void TZM1026Component::trigger_touch_(bool touched) { this->on_touch_.call(touched); }
void TZM1026Component::trigger_match_(uint16_t id) { this->on_match_.call(id); }
void TZM1026Component::trigger_no_match_() { this->on_no_match_.call(); }
void TZM1026Component::trigger_enroll_success_(uint16_t id) { this->on_enroll_success_.call(id); }
void TZM1026Component::trigger_error_(uint8_t code) { this->on_error_.call(code); }


void TZM1026Component::apply_uart_baud_rate_(uint32_t baud) {
  this->current_baud_rate_ = baud;
#ifdef USE_ESP32
  if (this->parent_ != nullptr) {
    this->parent_->set_baud_rate(baud);
    this->parent_->load_settings();
  }
#elif defined(USE_ESP8266)
  if (this->parent_ != nullptr) {
    this->parent_->set_baud_rate(baud);
    this->parent_->load_settings();
  }
#else
  // Platform khac: chua co API doi baud luc runtime duoc xac minh - chi ghi
  // nhan bien noi bo va canh bao, tranh desync cam (sensor doi baud nhung
  // UART giu baud cu). Can kiem chung phan cung truoc khi mo rong.
  ESP_LOGW(TAG, "Baud rate change to %u not applied on this platform; UART bus rate unchanged",
           static_cast<unsigned>(baud));
#endif
}

const char *TZM1026Component::ack_name_(uint8_t code) const {
  switch (code) {
    case ACK_SUCCESS: return "SUCCESS";
    case ACK_FAIL: return "FAIL";
    case ACK_FULL: return "FULL";
    case ACK_NOUSER: return "NOUSER";
    case ACK_USER_EXIST: return "USER_EXIST";
    case ACK_TIMEOUT: return "TIMEOUT";
    case ACK_HARDWAREERROR: return "HARDWARE_ERROR";
    case ACK_IMAGEERROR: return "IMAGE_ERROR";
    case ACK_ALGORITHMFAIL: return "ALGORITHM_FAIL";
    case ACK_HOMOLOGYFAIL: return "HOMOLOGY_FAIL";
    case ACK_BREAK: return "BREAK";
    default: return "UNKNOWN";
  }
}

void TZM1026Component::command_failed_(uint8_t status, const char *message) {
  const bool was_enrolling = this->state_ == State::ENROLL_WAIT_TOUCH_1 ||
                              this->state_ == State::ENROLL_STEP_1 ||
                              this->state_ == State::ENROLL_WAIT_LIFT_1 ||
                              this->state_ == State::ENROLL_WAIT_TOUCH_2 ||
                              this->state_ == State::ENROLL_STEP_2 ||
                              this->state_ == State::ENROLL_WAIT_LIFT_2 ||
                              this->state_ == State::ENROLL_WAIT_TOUCH_3 ||
                              this->state_ == State::ENROLL_STEP_3;

  this->last_status_ = status;
  if (this->last_status_sensor_ != nullptr) this->last_status_sensor_->publish_state(this->last_status_);
  this->publish_error_(message != nullptr ? message : this->ack_name_(status));
  this->trigger_error_(status);
  ESP_LOGW(TAG, "Command failed: 0x%02X (%s)", status, this->ack_name_(status));

  if (status == ACK_TIMEOUT) {
    // Theo Phu luc 2 datasheet: neu ESP bo cuoc cho phan hoi (timeout) trong
    // luc module co the van dang thuc su ban (dang chup anh/chay thuat
    // toan), KHONG duoc lang le quay ve READY - module se ket o trang thai
    // ban vinh vien (den LED sang mai) cho toi khi bi cat dien. Phai chu
    // dong gui khung "da doan" de ep module thoat ra, giong cancel_operation().
    while (this->available()) this->read();
    this->send_frame_(static_cast<uint8_t>(Command::HANDSHAKE_FE), 0, 0, 0);
  }

  this->pending_command_ = Command::NONE;
  this->operation_active_ = false;
  this->pending_auto_enroll_ = false;
  this->restore_auto_match_after_enroll_();

  if (was_enrolling && this->ready_) {
    this->no_finger_since_ = 0;
    this->state_ = State::IDLE_WAIT_LIFT;
    this->publish_status_("enroll_failed_wait_lift");
  } else {
    this->state_ = this->ready_ ? State::READY : State::BOOT_HANDSHAKE;
    this->publish_status_(this->ready_ ? "ready" : "handshake_failed");
  }
}

void TZM1026Component::command_success_status_(const Response &response) {
  this->last_status_ = response.status;
  if (this->last_status_sensor_ != nullptr) this->last_status_sensor_->publish_state(this->last_status_);
}

void TZM1026Component::start_command_(Command command, uint8_t p1, uint8_t p2, uint8_t p3,
                                       uint32_t timeout_ms, State next_state) {
  this->pending_command_ = command;
  this->waiting_command_p1_ = p1;
  this->waiting_command_p2_ = p2;
  this->waiting_command_p3_ = p3;
  this->command_deadline_ = millis() + timeout_ms;
  this->state_ = next_state;
  this->command_retries_ = 0;
  this->send_frame_(static_cast<uint8_t>(command), p1, p2, p3);
}

void TZM1026Component::retry_enroll_command_(Command command, uint8_t p1, uint8_t p2, uint8_t p3, State state) {
  this->enroll_step_retries_++;
  if (this->enroll_step_retries_ <= 2) {
    this->send_frame_(static_cast<uint8_t>(command), p1, p2, p3);
    this->command_deadline_ = millis() + this->response_timeout_;
    this->state_ = state;
    return;
  }
  this->command_failed_(ACK_FAIL, "ENROLL_RETRY_EXHAUSTED");
}

void TZM1026Component::begin_enroll_wait_touch_() {
  this->operation_active_ = true;
  this->operation_deadline_ = millis() + 30000;
  this->enroll_step_retries_ = 0;
  this->publish_error_("");
  this->publish_status_("Chờ đặt ngón tay lần 1");
  this->state_ = State::ENROLL_WAIT_TOUCH_1;
}

void TZM1026Component::suspend_auto_match_for_enroll_() {
  if (this->auto_match_suspended_) return;  // da tam tat roi, khong ghi de gia tri goc
  this->auto_match_before_enroll_ = this->auto_match_;
  this->auto_match_suspended_ = true;
  this->auto_match_ = false;
  if (this->auto_match_switch_ != nullptr) this->auto_match_switch_->publish_state(false);
}

void TZM1026Component::restore_auto_match_after_enroll_() {
  if (!this->auto_match_suspended_) return;  // khong dang tam tat, khong lam gi
  this->auto_match_suspended_ = false;
  this->auto_match_ = this->auto_match_before_enroll_;
  if (this->auto_match_switch_ != nullptr) this->auto_match_switch_->publish_state(this->auto_match_);
}

void TZM1026Component::start_enroll() {
  if (!this->ready_ || this->operation_active_) return;
  this->suspend_auto_match_for_enroll_();
  if (this->enroll_id_ == 0) {
    // Chua chon ID -> tu dong xin unused_id truoc, sau khi co ket qua se tu
    // gan vao enroll_id_ va bat dau enroll ngay (xem case State::UNUSED_WAIT
    // trong process_response_()), khoi phai bam rieng nut "Get Unused ID".
    this->operation_active_ = true;
    this->operation_deadline_ = millis() + 5000;
    this->pending_auto_enroll_ = true;
    this->publish_error_("");
    this->publish_status_("Đang lấy ID trống");
    this->start_command_(Command::GET_UNUSED, 0, 0, 0, 1000, State::UNUSED_WAIT);
    return;
  }
  this->begin_enroll_wait_touch_();
}

void TZM1026Component::start_match() {
  if (!this->ready_ || this->operation_active_) return;
  this->operation_active_ = true;
  this->operation_deadline_ = millis() + 10000;
  this->publish_error_("");
  this->publish_status_("Chờ đặt ngón tay");
  this->state_ = State::MATCH_WAIT;
}

void TZM1026Component::cancel_operation() {
  if (!this->operation_active_ && this->pending_command_ == Command::NONE) return;
  // Xa het byte con soi trong buffer UART truoc khi gui lenh huy - neu
  // khong, phan hoi tre cua lenh vua bi ngat (module co the dang xu ly
  // thuat toan, chua kip tra loi) se con nam trong buffer va lam nhieu lenh
  // tiep theo.
  while (this->available()) this->read();
  this->send_frame_(static_cast<uint8_t>(Command::HANDSHAKE_FE), 0, 0, 0);
  this->pending_command_ = Command::NONE;
  this->operation_active_ = false;
  // Huy ca trang thai "cho unused_id de tu dong enroll": neu giu lai, lan
  // bam "Get Unused ID" thu cong sau do se vo tinh kich hoat enroll ngoai y
  // muon (xem State::UNUSED_WAIT trong process_response_()).
  this->pending_auto_enroll_ = false;
  this->restore_auto_match_after_enroll_();  // neu dang cancel giua chung enroll thi bat lai auto-match nhu cu
  // Cho module 500ms de thuc su "buong" lenh cu (dang xu ly anh van tay co
  // the mat toi vai tram ms) truoc khi ESP duoc phep gui lenh moi (dac biet
  // la auto-match tu dong bắn lai ngay neu tay van con dat tren cam bien).
  this->post_cancel_until_ = millis() + 500;
  this->state_ = this->ready_ ? State::READY : State::BOOT_HANDSHAKE;
  this->publish_status_(this->ready_ ? "Đã hủy" : "Đang kết nối");
}

void TZM1026Component::delete_selected() {
  // Chi "arm" (ghi nho ID muon xoa + het han sau 15s) - KHONG xoa ngay.
  // Phai bam them nut Confirm/Apply (confirm_delete()) trong 15s de thuc su
  // xoa, tranh xoa nham khi lo tay bam sai ID hoac bam nham nut.
  if (!this->ready_ || this->operation_active_) return;
  if (this->delete_id_ == 0) {
    // FIX: delete_id_ mac dinh 0 (chua chon) thay vi 1 ngam - UI hien o trong
    // nen truoc day bam "Dat lenh Xoa ID" se arm xoa ID 1 ma nguoi dung khong hay.
    this->publish_status_("Chưa chọn ID cần xóa");
    return;
  }
  this->delete_armed_ = true;
  this->delete_all_armed_ = false;
  this->delete_confirm_deadline_ = millis() + DELETE_CONFIRM_WINDOW_MS;
  char buf[40];
  snprintf(buf, sizeof(buf), "Chờ xác nhận xóa ID: %u", this->delete_id_);
  this->publish_status_(buf);
}

void TZM1026Component::delete_all() {
  // Cung chi "arm", giong delete_selected() - can bam Confirm/Apply de
  // thuc su xoa toan bo du lieu van tay (hanh dong khong the hoan tac).
  if (!this->ready_ || this->operation_active_) return;
  this->delete_all_armed_ = true;
  this->delete_armed_ = false;
  this->delete_confirm_deadline_ = millis() + DELETE_CONFIRM_WINDOW_MS;
  this->publish_status_("Chờ xác nhận xóa toàn bộ");
}

void TZM1026Component::confirm_delete() {
  if (!this->ready_ || this->operation_active_) return;
  if (this->delete_armed_) {
    this->delete_armed_ = false;
    this->do_delete_selected_();
  } else if (this->delete_all_armed_) {
    this->delete_all_armed_ = false;
    this->do_delete_all_();
  } else {
    // Khong co gi dang cho xac nhan - bam nham thi khong lam gi ca.
    this->publish_status_("Không có thao tác chờ xác nhận");
  }
}

void TZM1026Component::do_delete_selected_() {
  this->operation_active_ = true;
  this->operation_deadline_ = millis() + 3000;
  this->publish_error_("");
  this->publish_status_("Đang xóa vân tay");
  this->start_command_(Command::DELETE_USER, uint8_t(this->delete_id_ >> 8), uint8_t(this->delete_id_ & 0xFF), this->delete_role_, 1500, State::DELETE_WAIT);
}

void TZM1026Component::do_delete_all_() {
  this->operation_active_ = true;
  this->operation_deadline_ = millis() + 3000;
  this->publish_error_("");
  this->publish_status_("Đang xóa toàn bộ vân tay");
  this->start_command_(Command::DELETE_ALL, 0, 0, 0, 1500, State::DELETE_ALL_WAIT);
}

void TZM1026Component::refresh_count() {
  if (!this->ready_ || this->operation_active_) return;
  this->operation_active_ = true;
  this->operation_deadline_ = millis() + 3000;  // FIX: deadline cu con sot lai -> OPERATION_TIMEOUT gia
  this->publish_status_("Đang lấy số lượng");
  this->start_command_(Command::GET_COUNT, 0, 0, 0, 1000, State::COUNT_WAIT);
}

void TZM1026Component::request_unused_id() {
  if (!this->ready_ || this->operation_active_) return;
  this->operation_active_ = true;
  this->operation_deadline_ = millis() + 3000;  // FIX: deadline cu con sot lai -> OPERATION_TIMEOUT gia
  this->publish_status_("Đang lấy ID trống");
  this->start_command_(Command::GET_UNUSED, 0, 0, 0, 1000, State::UNUSED_WAIT);
}

void TZM1026Component::request_role() {
  if (!this->ready_ || this->operation_active_) return;
  this->operation_active_ = true;
  this->operation_deadline_ = millis() + 3000;  // FIX: deadline cu con sot lai -> OPERATION_TIMEOUT gia
  this->publish_error_("");
  this->publish_status_("Đang lấy Role");
  this->start_command_(Command::GET_ROLE, uint8_t(this->role_query_id_ >> 8), uint8_t(this->role_query_id_ & 0xFF), 0,
                        500, State::ROLE_WAIT);
}

uint32_t TZM1026Component::baud_from_id_(uint8_t id) const {
  switch (id) {
    case 1: return 9600;
    case 2: return 19200;
    case 3: return 38400;
    case 4: return 57600;
    case 5: return 115200;
    default: return 115200;
  }
}

void TZM1026Component::set_baud_rate() {
  if (!this->ready_ || this->operation_active_ || this->baud_rate_id_ < 1 || this->baud_rate_id_ > 5) return;
  this->operation_active_ = true;
  this->operation_deadline_ = millis() + 3000;  // FIX: deadline cu con sot lai -> OPERATION_TIMEOUT gia
  this->publish_status_("Đang đổi tốc độ UART");
  this->start_command_(Command::SET_BAUD, 0, this->baud_rate_id_, 1, 1000, State::BAUD_WAIT);
}

void TZM1026Component::finish_operation_() {
  this->pending_command_ = Command::NONE;
  this->operation_active_ = false;
  this->state_ = State::IDLE_WAIT_LIFT;
  this->no_finger_since_ = 0;
  this->publish_status_("Đang chờ nhấc ngón tay");
}

void TZM1026Component::process_touch_() {
  const bool raw = this->is_touched_raw_();
  const uint32_t now = millis();

  if (raw != this->touch_candidate_) {
    // Gia tri raw vua doi - bat dau/tinh lai dong ho on dinh cho gia tri moi.
    this->touch_candidate_ = raw;
    this->touch_candidate_since_ = now;
  }

  if (raw != this->last_touch_ && (now - this->touch_candidate_since_) >= TOUCH_DEBOUNCE_MS) {
    // raw da giu nguyen lien tuc >= 30ms - chap nhan day la thay doi trang
    // thai that, khong phai nhieu/spike ngan.
    this->last_touch_ = raw;
    if (this->touch_sensor_ != nullptr) this->touch_sensor_->publish_state(raw);
    this->trigger_touch_(raw);
  }

  if (!this->last_touch_) {
    if (this->no_finger_since_ == 0) this->no_finger_since_ = now;
  } else {
    this->no_finger_since_ = 0;
  }
}

void TZM1026Component::process_response_(const Response &response) {
  if (this->state_ == State::BOOT_HANDSHAKE) {
    this->handle_handshake_response_(response);
    return;
  }

  if (this->pending_command_ == Command::NONE) return;
  this->command_success_status_(response);

  // MATCH_1TON: Q1/Q2 mang user_id khop. Gia tri khac 0 duoc coi la ket qua
  // match; xu ly MATCH_STEP truoc cong kiem tra ACK chung ben duoi de ket qua
  // khong bi loai boi mot status gate chung. Thu tu nay giu nguyen hanh vi
  // giao thuc cua cau hinh dang chay (nguoi dung bao cao da test phan cung)
  // va khong dua ra khang dinh nao ve thu vien ben thu ba.
  // Comment nay chi mo ta behavior hien tai. No khong thay doi thuat toan
  // match, khong thay doi wire values, va khong dua ra ket luan nao ve Q3.
  // Day la ghi chu provenance/behavior, khong phai tham chieu den source khac.
  if (this->state_ == State::MATCH_STEP) {
    this->pending_command_ = Command::NONE;
    this->last_id_ = response.user_id;
    if (this->last_id_sensor_ != nullptr) this->last_id_sensor_->publish_state(this->last_id_);
    if (response.user_id != 0) {
      this->trigger_match_(response.user_id);
      this->publish_status_("Đã nhận diện");
    } else {
      this->trigger_no_match_();
      this->publish_status_("Không nhận diện được");
    }
    this->operation_active_ = false;
    this->state_ = State::IDLE_WAIT_LIFT;
    return;
  }

  if (response.status != ACK_SUCCESS) {
    if ((this->state_ == State::DELETE_WAIT) && response.status == ACK_NOUSER) {
      this->last_id_ = this->delete_id_;
      if (this->last_id_sensor_ != nullptr) this->last_id_sensor_->publish_state(this->last_id_);
      this->publish_status_("ID không tồn tại");
      this->finish_operation_();
      return;
    }
    if (this->state_ == State::ROLE_WAIT && response.status == ACK_NOUSER) {
      this->pending_command_ = Command::NONE;
      this->last_role_ = 0xFF;
      if (this->role_sensor_ != nullptr) this->role_sensor_->publish_state(NAN);
      this->publish_status_("Không tìm thấy người dùng");
      this->operation_active_ = false;
      this->state_ = State::READY;
      return;
    }
    if ((this->state_ == State::ENROLL_STEP_1 || this->state_ == State::ENROLL_STEP_2 || this->state_ == State::ENROLL_STEP_3) &&
        this->enroll_step_retries_ < 2 && response.status == ACK_FAIL) {
      this->retry_enroll_command_(this->pending_command_, this->waiting_command_p1_, this->waiting_command_p2_, this->waiting_command_p3_, this->state_);
      return;
    }
    this->command_failed_(response.status, this->ack_name_(response.status));
    return;
  }

  switch (this->state_) {
    case State::ENROLL_STEP_1:
      this->pending_command_ = Command::NONE;
      this->enroll_step_retries_ = 0;
      this->state_ = State::ENROLL_WAIT_LIFT_1;
      this->publish_status_("Nhấc ngón tay lên");
      return;
    case State::ENROLL_STEP_2:
      this->pending_command_ = Command::NONE;
      this->enroll_step_retries_ = 0;
      this->state_ = State::ENROLL_WAIT_LIFT_2;
      this->publish_status_("Nhấc ngón tay lên");
      return;
      
    case State::ENROLL_STEP_3:
      this->pending_command_ = Command::NONE;
      this->last_id_ = response.user_id;
      if (this->last_id_sensor_ != nullptr) this->last_id_sensor_->publish_state(this->last_id_);
      this->trigger_enroll_success_(response.user_id);
      this->publish_status_("Đăng ký thành công");
      this->operation_active_ = false;
      this->restore_auto_match_after_enroll_();
      // Reset enroll_id_ ve 0 (= "auto") ngay sau khi enroll xong, de lan
      // bam Enroll tiep theo tu dong xin unused_id moi, khong bi dinh lai
      // ID vua dung (se gay USER_EXIST/ghi de nham).
      this->enroll_id_ = 0;
      if (this->enroll_id_number_ != nullptr) this->enroll_id_number_->publish_state(0);
      this->state_ = State::IDLE_WAIT_LIFT;
      return;  
 
    // State::MATCH_STEP da duoc xu ly som hon (truoc cong kiem tra status
    // chung), khong con roi toi day nua - xem doan dau process_response_().
    case State::COUNT_WAIT:
      this->pending_command_ = Command::NONE;
      this->finger_count_ = response.user_id;
      if (this->count_sensor_ != nullptr) this->count_sensor_->publish_state(this->finger_count_);
      this->publish_status_("Đang chờ nhấc ngón tay");
      this->operation_active_ = false;
      this->state_ = State::READY;
      return;
    case State::UNUSED_WAIT:
      this->pending_command_ = Command::NONE;
      this->unused_id_ = response.user_id;
      if (this->unused_id_sensor_ != nullptr) this->unused_id_sensor_->publish_state(this->unused_id_);
      if (this->pending_auto_enroll_) {
        // Vua xin unused_id rieng cho muc dich tu dong enroll -> gan ID nay
        // cho enroll_id_ (dong bo luon so tren entity "Enroll ID" de nguoi
        // dung thay dung ID nao vua duoc dung), roi bat dau enroll ngay,
        // khong tra ve READY giua chung.
        this->pending_auto_enroll_ = false;
        if (this->unused_id_ == 0) {
          // Module bao khong con cho trong (hoac 0 khong hop le) -> huy, bao loi ro rang.
          this->command_failed_(ACK_FULL, "NO_UNUSED_ID_AVAILABLE");
          return;
        }
        this->enroll_id_ = this->unused_id_;
        if (this->enroll_id_number_ != nullptr) this->enroll_id_number_->publish_state(this->enroll_id_);
        this->begin_enroll_wait_touch_();
        return;
      }
      this->publish_status_("Sẵn sàng");
      this->operation_active_ = false;
      this->state_ = State::READY;
      return;
    case State::ROLE_WAIT:
      // GIA DINH role nam o Q1/Q2 (response.user_id) - xem chu thich o
      // request_role() trong header. Q3 (response.status) da == ACK_SUCCESS
      // tai diem nay.
      this->pending_command_ = Command::NONE;
      this->last_role_ = static_cast<uint8_t>(response.user_id & 0xFF);
      if (this->role_sensor_ != nullptr) this->role_sensor_->publish_state(this->last_role_);
      this->publish_status_("Đã lấy Role");
      this->operation_active_ = false;
      this->state_ = State::READY;
      return;
    case State::DELETE_WAIT:
      this->pending_command_ = Command::NONE;
      this->last_id_ = this->delete_id_;
      if (this->last_id_sensor_ != nullptr) this->last_id_sensor_->publish_state(this->last_id_);
      this->publish_status_("Đã xóa vân tay");
      this->operation_active_ = false;
      this->state_ = State::READY;
      return;
    case State::DELETE_ALL_WAIT:
      this->pending_command_ = Command::NONE;
      this->finger_count_ = 0;
      if (this->count_sensor_ != nullptr) this->count_sensor_->publish_state(this->finger_count_);
      this->publish_status_("Đã xóa hết");
      this->operation_active_ = false;
      this->state_ = State::READY;
      return;
    case State::BAUD_WAIT: {
      this->pending_command_ = Command::NONE;
      const uint32_t new_baud = this->baud_from_id_(this->baud_rate_id_);
      this->current_baud_rate_ = new_baud;
      if (this->baud_sensor_ != nullptr) this->baud_sensor_->publish_state(new_baud);
      this->apply_uart_baud_rate_(new_baud);
      this->publish_status_("Đã đổi tốc độ UART");
      this->operation_active_ = false;
      this->state_ = State::READY;
      return;
    }
    default:
      this->pending_command_ = Command::NONE;
      this->operation_active_ = false;
      this->state_ = State::READY;
      return;
  }
}

void TZM1026Component::loop() {
  const uint32_t now = millis();
  this->process_touch_();

  Response response;
  if (this->read_response_(response)) this->process_response_(response);

  if (this->state_ == State::BOOT_HANDSHAKE) {
    if (now > this->handshake_deadline_) {
      if (this->handshake_phase_ == 1 && this->command_retries_ < 2) {
        this->command_retries_++;
        this->send_frame_(static_cast<uint8_t>(Command::HANDSHAKE_FE), 0, 0, 0);
        this->handshake_deadline_ = now + std::max<uint32_t>(300, this->handshake_timeout_);
      } else if (this->handshake_phase_ == 2 && this->command_retries_ < 2) {
        this->command_retries_++;
        while (this->available()) this->read();
        this->send_frame_(static_cast<uint8_t>(Command::HANDSHAKE_FD), 0, 0, 0);
        this->handshake_deadline_ = now + 500;
      } else {
        this->set_ready_(false);
        this->publish_error_("HANDSHAKE_FAILED");
        this->trigger_error_(ACK_FAIL);
        this->publish_status_("Kết nối thất bại");
        this->command_retries_ = 0;
        this->handshake_phase_ = 1;
        this->send_frame_(static_cast<uint8_t>(Command::HANDSHAKE_FE), 0, 0, 0);
        this->handshake_deadline_ = now + std::max<uint32_t>(300, this->handshake_timeout_);
      }
    }
    return;
  }

  // Tu huy trang thai "cho xac nhan xoa" neu qua 15s khong bam Confirm,
  // tranh vo tinh xoa nham rat lau sau khi bam Delete/Delete ALL.
  if ((this->delete_armed_ || this->delete_all_armed_) && now > this->delete_confirm_deadline_) {
    this->delete_armed_ = false;
    this->delete_all_armed_ = false;
    this->publish_status_("Hết thời gian xác nhận xóa");
  }

  // Deferred operations after touch/lift steps.
  if (this->operation_active_) {
    if (now > this->operation_deadline_) {
      this->command_failed_(ACK_TIMEOUT, "OPERATION_TIMEOUT");
      return;
    }
  }

  if (this->pending_command_ != Command::NONE && now > this->command_deadline_) {
    if (this->state_ == State::ENROLL_STEP_1 || this->state_ == State::ENROLL_STEP_2 || this->state_ == State::ENROLL_STEP_3) {
      this->retry_enroll_command_(this->pending_command_, this->waiting_command_p1_, this->waiting_command_p2_, this->waiting_command_p3_, this->state_);
    } else {
      this->command_failed_(ACK_TIMEOUT, "UART_TIMEOUT");
    }
    return;
  }

  switch (this->state_) {
    case State::ENROLL_WAIT_TOUCH_1:
      if (this->is_touched()) {
        this->enroll_step_retries_ = 0;
        this->publish_status_("Đang đăng ký lần 1");
        this->start_command_(Command::ENROLL_1, uint8_t(this->enroll_id_ >> 8), uint8_t(this->enroll_id_ & 0xFF), this->enroll_role_, this->response_timeout_, State::ENROLL_STEP_1);
      }
      break;
    case State::ENROLL_WAIT_LIFT_1:
      if (!this->is_touched()) {
        if (this->no_finger_since_ == 0) this->no_finger_since_ = now;
        if (now - this->no_finger_since_ >= 300) {
          this->state_ = State::ENROLL_WAIT_TOUCH_2;
          this->publish_status_("Chờ đặt ngón tay lần 2");
          this->no_finger_since_ = 0;
        }
      } else {
        this->no_finger_since_ = 0;
      }
      break;
    case State::ENROLL_WAIT_TOUCH_2:
      if (this->is_touched()) {
        this->enroll_step_retries_ = 0;
        this->publish_status_("Đang đăng ký lần 2");
        this->start_command_(Command::ENROLL_2, 0, 0, 0, this->response_timeout_, State::ENROLL_STEP_2);
      }
      break;
    case State::ENROLL_WAIT_LIFT_2:
      if (!this->is_touched()) {
        if (this->no_finger_since_ == 0) this->no_finger_since_ = now;
        if (now - this->no_finger_since_ >= 300) {
          this->state_ = State::ENROLL_WAIT_TOUCH_3;
          this->publish_status_("Chờ đặt ngón tay lần 3");
          this->no_finger_since_ = 0;
        }
      } else {
        this->no_finger_since_ = 0;
      }
      break;
    case State::ENROLL_WAIT_TOUCH_3:
      if (this->is_touched()) {
        this->enroll_step_retries_ = 0;
        this->publish_status_("Đang đăng ký lần 3");
        this->start_command_(Command::ENROLL_3, 0, 0, 0, this->response_timeout_, State::ENROLL_STEP_3);
      }
      break;
    case State::MATCH_WAIT:
      if (this->is_touched()) {
        this->publish_status_("Đang nhận diện");
        this->start_command_(Command::MATCH_1TON, 0, 0, this->match_role_, this->response_timeout_, State::MATCH_STEP);
      }
      break;
    case State::READY:
      if (this->auto_match_ && this->is_touched() && !this->operation_active_ && now > this->post_cancel_until_) {
        this->operation_active_ = true;
        this->operation_deadline_ = now + 10000;
        this->publish_error_("");
        this->publish_status_("Đang nhận diện");
        this->start_command_(Command::MATCH_1TON, 0, 0, this->match_role_, this->response_timeout_, State::MATCH_STEP);
      }
      break;
    case State::IDLE_WAIT_LIFT:
      if (!this->is_touched()) {
        if (this->no_finger_since_ == 0) this->no_finger_since_ = now;
        if (now - this->no_finger_since_ >= 300) {
          this->state_ = State::READY;
          this->publish_status_("Sẵn sàng");
          this->no_finger_since_ = 0;
        }
      } else {
        this->no_finger_since_ = 0;
      }
      break;
    case State::WAIT_RESPONSE:
      if (now > this->command_deadline_) {
        this->command_failed_(ACK_TIMEOUT, "UART_TIMEOUT");
      }
      break;
    default:
      break;
  }
}

void TZM1026BinarySensor::update_from_parent() {
  if (this->parent_ == nullptr) return;
  this->publish_state(this->type_ == TZM1026BinarySensorType::TOUCH ? this->parent_->is_touched() : this->parent_->is_ready());
}

void TZM1026Sensor::update_from_parent() {
  if (this->parent_ == nullptr) return;
  switch (this->type_) {
    case TZM1026SensorType::COUNT: this->publish_state(this->parent_->finger_count()); break;
    case TZM1026SensorType::LAST_ID: this->publish_state(this->parent_->last_id()); break;
    case TZM1026SensorType::LAST_STATUS: this->publish_state(this->parent_->last_status()); break;
    case TZM1026SensorType::UNUSED_ID: this->publish_state(this->parent_->unused_id()); break;
    case TZM1026SensorType::BAUD: this->publish_state(this->parent_->baud_rate()); break;
    case TZM1026SensorType::ROLE: this->publish_state(this->parent_->last_role()); break;
  }
}

void TZM1026TextSensor::update_from_parent() {
  if (this->parent_ == nullptr) return;
  if (this->type_ == TZM1026TextSensorType::STATUS) this->publish_state(this->parent_->status_text());
  else this->publish_state(this->parent_->error_text());
}


void TZM1026Number::control(float value) {
  switch (this->type_) {
    case TZM1026NumberType::ENROLL_ID: this->parent_->set_enroll_id(static_cast<uint16_t>(value)); break;
    case TZM1026NumberType::ENROLL_ROLE: this->parent_->set_enroll_role(static_cast<uint8_t>(value)); break;
    case TZM1026NumberType::DELETE_ID: this->parent_->set_delete_id(static_cast<uint16_t>(value)); break;
    case TZM1026NumberType::DELETE_ROLE: this->parent_->set_delete_role(static_cast<uint8_t>(value)); break;
    case TZM1026NumberType::MATCH_ROLE: this->parent_->set_match_role(static_cast<uint8_t>(value)); break;
    case TZM1026NumberType::BAUD_RATE_ID: this->parent_->set_baud_rate_id(static_cast<uint8_t>(value)); break;
    case TZM1026NumberType::ROLE_QUERY_ID: this->parent_->set_role_query_id(static_cast<uint16_t>(value)); break;
  }
  this->publish_state(value);
}

void TZM1026Button::press_action() {
  switch (this->type_) {
    case TZM1026ButtonType::ENROLL: this->parent_->start_enroll(); break;
    case TZM1026ButtonType::MATCH: this->parent_->start_match(); break;
    case TZM1026ButtonType::CANCEL: this->parent_->cancel_operation(); break;
    case TZM1026ButtonType::DELETE: this->parent_->delete_selected(); break;
    case TZM1026ButtonType::DELETE_ALL: this->parent_->delete_all(); break;
    case TZM1026ButtonType::REFRESH: this->parent_->refresh_count(); break;
    case TZM1026ButtonType::UNUSED_ID: this->parent_->request_unused_id(); break;
    case TZM1026ButtonType::SET_BAUDRATE: this->parent_->set_baud_rate(); break;
    case TZM1026ButtonType::GET_ROLE: this->parent_->request_role(); break;
    case TZM1026ButtonType::CONFIRM_DELETE: this->parent_->confirm_delete(); break;
  }
}

void TZM1026Switch::write_state(bool state) {
  this->parent_->set_auto_match_user(state);
  this->publish_state(state);
}

}  // namespace tzm1026
}  // namespace esphome
