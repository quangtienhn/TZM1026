#pragma once

#include <cstdint>
#include <string>
#include <utility>

#include "esphome/core/automation.h"
#include "esphome/core/component.h"
#include "esphome/core/gpio.h"
#include "esphome/components/binary_sensor/binary_sensor.h"
#include "esphome/components/button/button.h"
#include "esphome/components/switch/switch.h"
#include "esphome/components/number/number.h"
#include "esphome/components/sensor/sensor.h"
#include "esphome/components/text_sensor/text_sensor.h"
#include "esphome/components/uart/uart.h"

namespace esphome {
namespace tzm1026 {

static constexpr const char *const TAG = "tzm1026";

enum Ack : uint8_t {
  ACK_SUCCESS = 0x00,
  ACK_FAIL = 0x01,
  ACK_FULL = 0x04,
  ACK_NOUSER = 0x05,
  ACK_USER_EXIST = 0x07,
  ACK_TIMEOUT = 0x08,
  ACK_HARDWAREERROR = 0x0A,
  ACK_IMAGEERROR = 0x10,
  ACK_ALGORITHMFAIL = 0x11,
  ACK_HOMOLOGYFAIL = 0x12,
  ACK_BREAK = 0x18,
};

enum class State : uint8_t {
  BOOT_HANDSHAKE,
  READY,
  WAIT_RESPONSE,
  ENROLL_WAIT_TOUCH_1,
  ENROLL_STEP_1,
  ENROLL_WAIT_LIFT_1,
  ENROLL_WAIT_TOUCH_2,
  ENROLL_STEP_2,
  ENROLL_WAIT_LIFT_2,
  ENROLL_WAIT_TOUCH_3,
  ENROLL_STEP_3,
  MATCH_WAIT,
  MATCH_STEP,
  COUNT_WAIT,
  UNUSED_WAIT,
  DELETE_WAIT,
  DELETE_ALL_WAIT,
  BAUD_WAIT,
  CANCEL_WAIT,
  IDLE_WAIT_LIFT,
  ROLE_WAIT,
};

enum class Command : uint8_t {
  NONE = 0,
  HANDSHAKE_FE = 0xFE,
  HANDSHAKE_FD = 0xFD,
  ENROLL_1 = 0x01,
  ENROLL_2 = 0x02,
  ENROLL_3 = 0x03,
  DELETE_USER = 0x04,
  DELETE_ALL = 0x05,
  GET_COUNT = 0x09,
  GET_ROLE = 0x0A,
  MATCH_1TO1 = 0x0B,
  MATCH_1TON = 0x0C,
  GET_UNUSED = 0x0D,
  SET_BAUD = 0x21,
};

struct Response {
  bool valid{false};
  uint8_t type{0};
  uint16_t user_id{0};
  uint8_t status{0};
  uint8_t raw[8]{};
};

class TZM1026Component;

enum class TZM1026BinarySensorType : uint8_t { TOUCH, READY };
enum class TZM1026SensorType : uint8_t { COUNT, LAST_ID, LAST_STATUS, UNUSED_ID, BAUD, ROLE };
enum class TZM1026TextSensorType : uint8_t { STATUS, ERROR };
enum class TZM1026NumberType : uint8_t { ENROLL_ID, ENROLL_ROLE, DELETE_ID, DELETE_ROLE, MATCH_ROLE, BAUD_RATE_ID, ROLE_QUERY_ID };
enum class TZM1026ButtonType : uint8_t { ENROLL, MATCH, CANCEL, DELETE, DELETE_ALL, REFRESH, UNUSED_ID, SET_BAUDRATE, GET_ROLE, CONFIRM_DELETE };

// Compatibility aliases for ESPHome-generated main.cpp.
// The codegen currently emits namespace-level enum names (e.g. tzm1026::TOUCH)
// rather than scoped enum values (e.g. TZM1026BinarySensorType::TOUCH).
static constexpr TZM1026BinarySensorType TOUCH = TZM1026BinarySensorType::TOUCH;
static constexpr TZM1026BinarySensorType READY = TZM1026BinarySensorType::READY;
static constexpr TZM1026SensorType COUNT = TZM1026SensorType::COUNT;
static constexpr TZM1026SensorType LAST_ID = TZM1026SensorType::LAST_ID;
static constexpr TZM1026SensorType LAST_STATUS = TZM1026SensorType::LAST_STATUS;
static constexpr TZM1026SensorType BAUD = TZM1026SensorType::BAUD;
static constexpr TZM1026SensorType ROLE = TZM1026SensorType::ROLE;
static constexpr TZM1026TextSensorType STATUS = TZM1026TextSensorType::STATUS;
static constexpr TZM1026TextSensorType ERROR = TZM1026TextSensorType::ERROR;
static constexpr TZM1026NumberType ENROLL_ID = TZM1026NumberType::ENROLL_ID;
static constexpr TZM1026NumberType ENROLL_ROLE = TZM1026NumberType::ENROLL_ROLE;
static constexpr TZM1026NumberType DELETE_ID = TZM1026NumberType::DELETE_ID;
static constexpr TZM1026NumberType DELETE_ROLE = TZM1026NumberType::DELETE_ROLE;
static constexpr TZM1026NumberType MATCH_ROLE = TZM1026NumberType::MATCH_ROLE;
static constexpr TZM1026NumberType BAUD_RATE_ID = TZM1026NumberType::BAUD_RATE_ID;
static constexpr TZM1026NumberType ROLE_QUERY_ID = TZM1026NumberType::ROLE_QUERY_ID;
static constexpr TZM1026ButtonType ENROLL = TZM1026ButtonType::ENROLL;
static constexpr TZM1026ButtonType MATCH = TZM1026ButtonType::MATCH;
static constexpr TZM1026ButtonType CANCEL = TZM1026ButtonType::CANCEL;
static constexpr TZM1026ButtonType DELETE = TZM1026ButtonType::DELETE;
static constexpr TZM1026ButtonType DELETE_ALL = TZM1026ButtonType::DELETE_ALL;
static constexpr TZM1026ButtonType REFRESH = TZM1026ButtonType::REFRESH;
static constexpr TZM1026ButtonType SET_BAUDRATE = TZM1026ButtonType::SET_BAUDRATE;
static constexpr TZM1026ButtonType GET_ROLE = TZM1026ButtonType::GET_ROLE;
static constexpr TZM1026ButtonType CONFIRM_DELETE = TZM1026ButtonType::CONFIRM_DELETE;

// UNUSED_ID is used by both the sensor and button platforms. A small proxy
// object allows the same generated namespace symbol to convert to either enum.
struct TZM1026UnusedIdAlias {
  constexpr operator TZM1026SensorType() const { return TZM1026SensorType::UNUSED_ID; }
  constexpr operator TZM1026ButtonType() const { return TZM1026ButtonType::UNUSED_ID; }
};
static constexpr TZM1026UnusedIdAlias UNUSED_ID{};

class TZM1026BinarySensor : public binary_sensor::BinarySensor {
 public:
  TZM1026BinarySensor(TZM1026Component *parent, TZM1026BinarySensorType type) : parent_(parent), type_(type) {}
  void update_from_parent();
 protected:
  TZM1026Component *parent_;
  TZM1026BinarySensorType type_;
};

class TZM1026Sensor : public sensor::Sensor {
 public:
  TZM1026Sensor(TZM1026Component *parent, TZM1026SensorType type) : parent_(parent), type_(type) {}
  void update_from_parent();
 protected:
  TZM1026Component *parent_;
  TZM1026SensorType type_;
};

class TZM1026TextSensor : public text_sensor::TextSensor {
 public:
  TZM1026TextSensor(TZM1026Component *parent, TZM1026TextSensorType type) : parent_(parent), type_(type) {}
  void update_from_parent();
 protected:
  TZM1026Component *parent_;
  TZM1026TextSensorType type_;
};

class TZM1026Number : public number::Number {
 public:
  TZM1026Number(TZM1026Component *parent, TZM1026NumberType type) : parent_(parent), type_(type) {}
  void control(float value) override;
 protected:
  TZM1026Component *parent_;
  TZM1026NumberType type_;
};

class TZM1026Button : public button::Button {
 public:
  TZM1026Button(TZM1026Component *parent, TZM1026ButtonType type) : parent_(parent), type_(type) {}
  void press_action() override;
 protected:
  TZM1026Component *parent_;
  TZM1026ButtonType type_;
};

// Cong tac bat/tat auto-match luc runtime (khong can sua YAML/reflash). Chi
// co 1 loai cong dung nen khong can them tham so "type" nhu cac entity khac.
class TZM1026Switch : public switch_::Switch {
 public:
  explicit TZM1026Switch(TZM1026Component *parent) : parent_(parent) {}
 protected:
  void write_state(bool state) override;
  TZM1026Component *parent_;
};

class TZM1026Component : public Component, public uart::UARTDevice {
 public:
  TZM1026Component();

  void setup() override;
  void loop() override;
  void dump_config() override;

  void set_touch_pin(GPIOPin *pin) { touch_pin_ = pin; }
  void set_touch_active_high(bool value) { touch_active_high_ = value; }
  void set_auto_match(bool value) { auto_match_ = value; }
  // Ghi nhan y muon cua nguoi dung tu switch entity. Neu dang tam tat
  // auto-match vi enroll (suspend), giu auto_match_ = false de bao ve qua
  // trinh enroll nhung luu y muon moi vao auto_match_before_enroll_ de
  // restore dung sau khi enroll xong, tranh ghi de thay doi co chu dich.
  void set_auto_match_user(bool value) {
    if (this->auto_match_suspended_) {
      this->auto_match_before_enroll_ = value;
    } else {
      this->auto_match_ = value;
    }
  }
  bool auto_match_enabled() const { return auto_match_; }
  void set_auto_match_switch_entity(TZM1026Switch *s) { auto_match_switch_ = s; }
  void set_default_baud_rate(uint32_t value) { default_baud_rate_ = value; }
  void set_handshake_timeout(uint32_t value) { handshake_timeout_ = value; }
  void set_response_timeout(uint32_t value) { response_timeout_ = value; }

  bool is_ready() const { return state_ == State::READY || state_ == State::IDLE_WAIT_LIFT; }
  bool is_touched() const;  // gia tri DA DEBOUNCE, dung cho toan bo state machine (enroll/match/...)
  uint16_t finger_count() const { return finger_count_; }
  uint16_t enroll_id() const { return enroll_id_; }
  uint8_t enroll_role() const { return enroll_role_; }
  uint16_t delete_id() const { return delete_id_; }
  uint8_t delete_role() const { return delete_role_; }
  uint8_t match_role() const { return match_role_; }
  uint8_t baud_rate_id() const { return baud_rate_id_; }
  uint16_t last_id() const { return last_id_; }
  uint8_t last_status() const { return last_status_; }
  uint16_t unused_id() const { return unused_id_; }
  uint32_t baud_rate() const { return current_baud_rate_; }
  uint16_t role_query_id() const { return role_query_id_; }
  uint8_t last_role() const { return last_role_; }
  const std::string &status_text() const { return status_text_; }
  const std::string &error_text() const { return error_text_; }

  void set_enroll_id(uint16_t id) { enroll_id_ = id; }
  void set_enroll_role(uint8_t role) { enroll_role_ = role; }
  void set_delete_id(uint16_t id) {
    // Doi ID muc tieu trong luc dang "cho xac nhan xoa" thi huy vu khi xoa
    // cu, tranh xoa nham ID khong dinh xoa nua.
    if (this->delete_armed_ && id != this->delete_id_) {
      this->delete_armed_ = false;
      this->publish_status_("delete_disarmed_id_changed");
    }
    this->delete_id_ = id;
  }
  void set_delete_role(uint8_t role) { delete_role_ = role; }
  void set_match_role(uint8_t role) { match_role_ = role; }
  void set_baud_rate_id(uint8_t id) { baud_rate_id_ = id; }
  void set_role_query_id(uint16_t id) { role_query_id_ = id; }
  // Link nguoc toi entity "Enroll ID" de publish_state() lai khi component
  // tu dong gan ID (auto unused-id enroll) - de UI hien dung ID vua dung.
  void set_enroll_id_number_entity(TZM1026Number *n) { enroll_id_number_ = n; }

  void start_enroll();
  void start_match();
  void cancel_operation();
  void delete_selected();
  void delete_all();
  // Xac nhan thuc hien thao tac xoa (1 ID hoac xoa het) da duoc "arm" truoc
  // do boi delete_selected()/delete_all(). Neu khong co gi dang cho xac
  // nhan thi khong lam gi ca (an toan khi bam nham).
  void confirm_delete();
  void refresh_count();
  void request_unused_id();
  void set_baud_rate();
  // Truy van "role" (quyen han) cua 1 user_id (Command::GET_ROLE = 0x0A).
  // LUU Y: datasheet SFM-V1.7 khong mo ta ro Q1/Q2 hay Q3 mang gia tri role -
  // code nay GIA DINH gia tri role nam o Q1/Q2 (giong pattern cua GET_COUNT
  // va GET_UNUSED, ca 2 lenh nay dat gia tri tra ve vao Q1/Q2 chu khong phai
  // Q3). CAN kiem chung lai bang debugRawCapture() tren phan cung that; neu
  // sai, chi can doi last_role_ trong process_response_() sang doc response.status.
  void request_role();

  void set_touch_sensor(TZM1026BinarySensor *sensor) { touch_sensor_ = sensor; }
  void set_ready_sensor(TZM1026BinarySensor *sensor) { ready_sensor_ = sensor; }
  void set_count_sensor(TZM1026Sensor *sensor) { count_sensor_ = sensor; }
  void set_last_id_sensor(TZM1026Sensor *sensor) { last_id_sensor_ = sensor; }
  void set_last_status_sensor(TZM1026Sensor *sensor) { last_status_sensor_ = sensor; }
  void set_unused_id_sensor(TZM1026Sensor *sensor) { unused_id_sensor_ = sensor; }
  void set_baud_sensor(TZM1026Sensor *sensor) { baud_sensor_ = sensor; }
  void set_role_sensor(TZM1026Sensor *sensor) { role_sensor_ = sensor; }
  void set_status_text_sensor(TZM1026TextSensor *sensor) { status_text_sensor_ = sensor; }
  void set_error_text_sensor(TZM1026TextSensor *sensor) { error_text_sensor_ = sensor; }

  template<typename F> void add_on_match_callback(F &&callback) { on_match_.add(std::forward<F>(callback)); }
  template<typename F> void add_on_no_match_callback(F &&callback) { on_no_match_.add(std::forward<F>(callback)); }
  template<typename F> void add_on_enroll_success_callback(F &&callback) { on_enroll_success_.add(std::forward<F>(callback)); }
  template<typename F> void add_on_error_callback(F &&callback) { on_error_.add(std::forward<F>(callback)); }
  template<typename F> void add_on_touch_callback(F &&callback) { on_touch_.add(std::forward<F>(callback)); }

  void set_last_id_for_test(uint16_t id) { last_id_ = id; }

 protected:
  // Protocol helpers.
  uint8_t checksum_(const uint8_t *data);
  void send_frame_(uint8_t type, uint8_t p1, uint8_t p2, uint8_t p3);
  bool read_response_(Response &response);
  void start_command_(Command command, uint8_t p1, uint8_t p2, uint8_t p3, uint32_t timeout_ms, State next_state);
  void command_failed_(uint8_t status, const char *message);
  void command_success_status_(const Response &response);
  void process_response_(const Response &response);
  void process_touch_();
  bool is_touched_raw_() const;  // doc truc tiep pin, KHONG debounce - chi dung trong process_touch_()
  void start_handshake_();
  void handle_handshake_response_(const Response &response);
  void finish_operation_();
  void publish_all_();
  void publish_status_(const char *status);
  void publish_error_(const char *error);
  void do_delete_selected_();  // thuc thi xoa that su (sau khi da confirm)
  void do_delete_all_();       // thuc thi xoa het that su (sau khi da confirm)
  void begin_enroll_wait_touch_();  // buoc thuc su khoi dong enroll (cho tay lan 1)
  // Tu tat auto-match khi bat dau enroll (tranh auto-match tu bam vao ngay
  // giua qua trinh enroll), va tu bat lai dung gia tri cu sau khi enroll
  // ket thuc (thanh cong / that bai / bi cancel). An toan de goi nhieu lan
  // (idempotent, chi co tac dung 1 lan dau).
  void suspend_auto_match_for_enroll_();
  void restore_auto_match_after_enroll_();
  void trigger_touch_(bool touched);
  void trigger_match_(uint16_t id);
  void trigger_no_match_();
  void trigger_enroll_success_(uint16_t id);
  void trigger_error_(uint8_t code);
  void set_ready_(bool ready);
  void retry_enroll_command_(Command command, uint8_t p1, uint8_t p2, uint8_t p3, State state);
  uint32_t baud_from_id_(uint8_t id) const;
  void apply_uart_baud_rate_(uint32_t baud);
  const char *ack_name_(uint8_t code) const;

  GPIOPin *touch_pin_{nullptr};
  bool touch_active_high_{true};
  bool auto_match_{true};
  TZM1026Switch *auto_match_switch_{nullptr};
  bool auto_match_suspended_{false};    // dang bi tam tat vi dang enroll
  bool auto_match_before_enroll_{true}; // gia tri truoc do, de khoi phuc dung sau khi enroll xong
  bool ready_{false};
  bool last_touch_{false};
  bool operation_active_{false};
  bool pending_auto_enroll_{false};  // dang cho unused_id truoc khi tu dong bat dau enroll
  bool delete_armed_{false};         // da bam "Delete", dang cho bam "Confirm" (Apply)
  bool delete_all_armed_{false};     // da bam "Delete ALL", dang cho bam "Confirm" (Apply)
  uint32_t delete_confirm_deadline_{0};
  static constexpr uint32_t DELETE_CONFIRM_WINDOW_MS = 15000;  // het han vu neu khong xac nhan trong 15s
  uint8_t handshake_phase_{0};
  uint8_t command_retries_{0};
  uint8_t enroll_step_retries_{0};

  State state_{State::BOOT_HANDSHAKE};
  Command pending_command_{Command::NONE};
  uint32_t command_deadline_{0};
  uint32_t handshake_deadline_{0};
  uint32_t operation_deadline_{0};
  uint32_t no_finger_since_{0};
  uint32_t post_cancel_until_{0};  // cooldown sau cancel, cho module thoi gian "buong" lenh cu truoc khi nhan lenh moi
  bool touch_candidate_{false};       // gia tri raw dang duoc theo doi de debounce
  uint32_t touch_candidate_since_{0}; // luc gia tri raw hien tai bat dau on dinh
  static constexpr uint32_t TOUCH_DEBOUNCE_MS = 180;  // phai on dinh lien tuc 180ms moi duoc chap nhan doi trang thai
  uint32_t current_baud_rate_{115200};
  // Configuration values used by the non-blocking state machine.
  uint32_t default_baud_rate_{115200};
  uint32_t handshake_timeout_{1000};
  uint32_t response_timeout_{8000};

  uint16_t enroll_id_{0};
  uint8_t enroll_role_{1};
  uint16_t delete_id_{0};  // 0 = chua chon ID can xoa (xem delete_selected())
  uint8_t delete_role_{0};
  uint8_t match_role_{0};
  uint8_t baud_rate_id_{5};
  uint16_t role_query_id_{1};

  uint8_t waiting_command_p1_{0};
  uint8_t waiting_command_p2_{0};
  uint8_t waiting_command_p3_{0};

  uint16_t finger_count_{0};
  uint16_t last_id_{0};
  uint8_t last_status_{0xFF};
  uint16_t unused_id_{0};
  uint8_t last_role_{0xFF};

  std::string status_text_{"booting"};
  std::string error_text_{""};

  TZM1026BinarySensor *touch_sensor_{nullptr};
  TZM1026BinarySensor *ready_sensor_{nullptr};
  TZM1026Sensor *count_sensor_{nullptr};
  TZM1026Sensor *last_id_sensor_{nullptr};
  TZM1026Sensor *last_status_sensor_{nullptr};
  TZM1026Sensor *unused_id_sensor_{nullptr};
  TZM1026Sensor *baud_sensor_{nullptr};
  TZM1026Sensor *role_sensor_{nullptr};
  TZM1026Number *enroll_id_number_{nullptr};
  TZM1026TextSensor *status_text_sensor_{nullptr};
  TZM1026TextSensor *error_text_sensor_{nullptr};

  CallbackManager<void(uint16_t)> on_match_;
  CallbackManager<void()> on_no_match_;
  CallbackManager<void(uint16_t)> on_enroll_success_;
  CallbackManager<void(uint8_t)> on_error_;
  CallbackManager<void(bool)> on_touch_;

  uint8_t rx_buffer_[8]{};
  uint8_t rx_index_{0};
  bool rx_started_{false};
};

}  // namespace tzm1026
}  // namespace esphome
