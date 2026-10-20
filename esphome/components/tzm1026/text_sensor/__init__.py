import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.components import text_sensor
from esphome.const import CONF_ID

from .. import CONF_TZM1026_ID, CONF_TYPE, TZM1026Component, TZM1026TextSensor, TZM1026TextSensorType

TYPES = {
    "status": "STATUS",
    "error": "ERROR",
}

CONFIG_SCHEMA = text_sensor.text_sensor_schema(TZM1026TextSensor).extend(
    {
        cv.Required(CONF_TZM1026_ID): cv.use_id(TZM1026Component),
        cv.Required(CONF_TYPE): cv.one_of(*TYPES, lower=True),
    }
)


async def to_code(config):
    parent = await cg.get_variable(config[CONF_TZM1026_ID])
    # text_sensor.new_text_sensor() chi nhan (config) - tu tao Pvariable roi
    # register_text_sensor() rieng vi constructor can them (parent, type).
    var = cg.new_Pvariable(config[CONF_ID], parent, getattr(TZM1026TextSensorType, TYPES[config[CONF_TYPE]]))
    await text_sensor.register_text_sensor(var, config)
    if config[CONF_TYPE] == "status":
        cg.add(parent.set_status_text_sensor(var))
    else:
        cg.add(parent.set_error_text_sensor(var))
