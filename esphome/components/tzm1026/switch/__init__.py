import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.components import switch
from esphome.const import CONF_ID

from .. import CONF_TZM1026_ID, TZM1026Component, TZM1026Switch

CONFIG_SCHEMA = switch.switch_schema(TZM1026Switch).extend(
    {
        cv.Required(CONF_TZM1026_ID): cv.use_id(TZM1026Component),
    }
)


async def to_code(config):
    parent = await cg.get_variable(config[CONF_TZM1026_ID])
    # switch.new_switch() chi nhan (config), khong forward them tham so cho
    # constructor -> tu tao Pvariable roi register_switch() rieng, giong
    # pattern da dung cho binary_sensor/sensor/text_sensor/button.
    var = cg.new_Pvariable(config[CONF_ID], parent)
    await switch.register_switch(var, config)
    cg.add(parent.set_auto_match_switch_entity(var))
