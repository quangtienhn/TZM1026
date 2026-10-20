import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.components import sensor
from esphome.const import CONF_ID

from .. import CONF_TZM1026_ID, CONF_TYPE, TZM1026Component, TZM1026Sensor, TZM1026SensorType

TYPES = {
    "count": "COUNT",
    "last_id": "LAST_ID",
    "last_status": "LAST_STATUS",
    "unused_id": "UNUSED_ID",
    "baud": "BAUD",
    "role": "ROLE",
}

CONFIG_SCHEMA = sensor.sensor_schema(TZM1026Sensor).extend(
    {
        cv.Required(CONF_TZM1026_ID): cv.use_id(TZM1026Component),
        cv.Required(CONF_TYPE): cv.one_of(*TYPES, lower=True),
    }
)


async def to_code(config):
    parent = await cg.get_variable(config[CONF_TZM1026_ID])
    # sensor.new_sensor() chi nhan (config), khong forward them tham so cho
    # constructor -> tu tao Pvariable roi register_sensor() rieng.
    var = cg.new_Pvariable(config[CONF_ID], parent, getattr(TZM1026SensorType, TYPES[config[CONF_TYPE]]))
    await sensor.register_sensor(var, config)
    setters = {
        "count": "set_count_sensor",
        "last_id": "set_last_id_sensor",
        "last_status": "set_last_status_sensor",
        "unused_id": "set_unused_id_sensor",
        "baud": "set_baud_sensor",
        "role": "set_role_sensor",
    }
    cg.add(getattr(parent, setters[config[CONF_TYPE]])(var))
