import esphome.codegen as cg
import esphome.config_validation as cv
from esphome import automation, pins
from esphome.components import switch, uart
from esphome.const import CONF_ID

DOMAIN = "tzm1026"

CONF_TOUCH_PIN = "touch_pin"
CONF_AUTO_MATCH = "auto_match"
CONF_TOUCH_ACTIVE_HIGH = "touch_active_high"
CONF_DEFAULT_BAUD_RATE = "default_baud_rate"
CONF_HANDSHAKE_TIMEOUT = "handshake_timeout"
CONF_RESPONSE_TIMEOUT = "response_timeout"
CONF_TZM1026_ID = "tzm1026_id"

CONF_ON_MATCH = "on_match"
CONF_ON_NO_MATCH = "on_no_match"
CONF_ON_ENROLL_SUCCESS = "on_enroll_success"
CONF_ON_ERROR = "on_error"
CONF_ON_TOUCH = "on_touch"

CONF_TYPE = "type"

TYPE_TOUCH = "touch"
TYPE_READY = "ready"
TYPE_COUNT = "count"
TYPE_LAST_ID = "last_id"
TYPE_LAST_STATUS = "last_status"
TYPE_UNUSED_ID = "unused_id"
TYPE_BAUD = "baud"
TYPE_STATUS = "status"
TYPE_ERROR = "error"
TYPE_ENROLL_ID = "enroll_id"
TYPE_ENROLL_ROLE = "enroll_role"
TYPE_DELETE_ID = "delete_id"
TYPE_DELETE_ROLE = "delete_role"
TYPE_MATCH_ROLE = "match_role"
TYPE_BAUD_RATE_ID = "baud_rate_id"
TYPE_ROLE_QUERY_ID = "role_query_id"
TYPE_ROLE = "role"
TYPE_ENROLL = "enroll"
TYPE_MATCH = "match"
TYPE_CANCEL = "cancel"
TYPE_DELETE = "delete"
TYPE_DELETE_ALL = "delete_all"
TYPE_REFRESH = "refresh"
TYPE_SET_BAUDRATE = "set_baudrate"
TYPE_GET_ROLE = "get_role"

tzm1026_ns = cg.esphome_ns.namespace(DOMAIN)
TZM1026Component = tzm1026_ns.class_("TZM1026Component", cg.Component, uart.UARTDevice)
TZM1026BinarySensor = tzm1026_ns.class_("TZM1026BinarySensor")
TZM1026Sensor = tzm1026_ns.class_("TZM1026Sensor")
TZM1026TextSensor = tzm1026_ns.class_("TZM1026TextSensor")
TZM1026Number = tzm1026_ns.class_("TZM1026Number")
TZM1026Button = tzm1026_ns.class_("TZM1026Button")
TZM1026Switch = tzm1026_ns.class_("TZM1026Switch", switch.Switch)
TZM1026BinarySensorType = tzm1026_ns.enum("TZM1026BinarySensorType")
TZM1026SensorType = tzm1026_ns.enum("TZM1026SensorType")
TZM1026TextSensorType = tzm1026_ns.enum("TZM1026TextSensorType")
TZM1026NumberType = tzm1026_ns.enum("TZM1026NumberType")
TZM1026ButtonType = tzm1026_ns.enum("TZM1026ButtonType")

DEPENDENCIES = ["uart"]

CONFIG_SCHEMA = cv.Schema(
    {
        cv.GenerateID(): cv.declare_id(TZM1026Component),
        cv.Required(CONF_TOUCH_PIN): pins.gpio_input_pin_schema,
        cv.Optional(CONF_AUTO_MATCH, default=True): cv.boolean,
        cv.Optional(CONF_TOUCH_ACTIVE_HIGH, default=True): cv.boolean,
        cv.Optional(CONF_DEFAULT_BAUD_RATE, default=115200): cv.int_range(min=1),
        cv.Optional(CONF_HANDSHAKE_TIMEOUT, default="1s"): cv.positive_time_period_milliseconds,
        cv.Optional(CONF_RESPONSE_TIMEOUT, default="8s"): cv.positive_time_period_milliseconds,
        cv.Optional(CONF_ON_MATCH): automation.validate_automation({}),
        cv.Optional(CONF_ON_NO_MATCH): automation.validate_automation({}),
        cv.Optional(CONF_ON_ENROLL_SUCCESS): automation.validate_automation({}),
        cv.Optional(CONF_ON_ERROR): automation.validate_automation({}),
        cv.Optional(CONF_ON_TOUCH): automation.validate_automation({}),
    }
).extend(cv.COMPONENT_SCHEMA).extend(uart.UART_DEVICE_SCHEMA)


async def to_code(config):
    cg.add_global(tzm1026_ns.using)
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    await uart.register_uart_device(var, config)

    touch_pin = await cg.gpio_pin_expression(config[CONF_TOUCH_PIN])
    cg.add(var.set_touch_pin(touch_pin))
    cg.add(var.set_auto_match(config[CONF_AUTO_MATCH]))
    cg.add(var.set_touch_active_high(config[CONF_TOUCH_ACTIVE_HIGH]))
    cg.add(var.set_default_baud_rate(config[CONF_DEFAULT_BAUD_RATE]))
    cg.add(var.set_handshake_timeout(config[CONF_HANDSHAKE_TIMEOUT]))
    cg.add(var.set_response_timeout(config[CONF_RESPONSE_TIMEOUT]))

    callbacks = (
        (CONF_ON_MATCH, "add_on_match_callback", [(cg.uint16, "id")]),
        (CONF_ON_NO_MATCH, "add_on_no_match_callback", []),
        (CONF_ON_ENROLL_SUCCESS, "add_on_enroll_success_callback", [(cg.uint16, "id")]),
        (CONF_ON_ERROR, "add_on_error_callback", [(cg.uint8, "code")]),
        (CONF_ON_TOUCH, "add_on_touch_callback", [(cg.bool_, "touched")]),
    )
    for conf_key, callback_method, args in callbacks:
        for conf in config.get(conf_key, []):
            await automation.build_callback_automation(var, callback_method, args, conf)
