import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.components import binary_sensor
from esphome.const import CONF_ID

from .. import CONF_TZM1026_ID, CONF_TYPE, TZM1026BinarySensor, TZM1026BinarySensorType, TZM1026Component

TYPES = {
    "touch": "TOUCH",
    "ready": "READY",
}

CONFIG_SCHEMA = binary_sensor.binary_sensor_schema(TZM1026BinarySensor).extend(
    {
        cv.Required(CONF_TZM1026_ID): cv.use_id(TZM1026Component),
        cv.Required(CONF_TYPE): cv.one_of(*TYPES, lower=True),
    }
)


async def to_code(config):
    parent = await cg.get_variable(config[CONF_TZM1026_ID])
    # binary_sensor.new_binary_sensor() chi nhan (config) va tu goi
    # cg.new_Pvariable(config[CONF_ID]) KHONG tham so - trong khi
    # TZM1026BinarySensor can constructor (parent, type). Vi vay phai tu tao
    # Pvariable voi day du tham so roi register rieng.
    var = cg.new_Pvariable(
        config[CONF_ID], parent, getattr(TZM1026BinarySensorType, TYPES[config[CONF_TYPE]])
    )
    await binary_sensor.register_binary_sensor(var, config)
    if config[CONF_TYPE] == "touch":
        cg.add(parent.set_touch_sensor(var))
    else:
        cg.add(parent.set_ready_sensor(var))
