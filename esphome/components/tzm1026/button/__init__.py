import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.components import button
from esphome.const import CONF_ID

from .. import CONF_TZM1026_ID, CONF_TYPE, TZM1026Button, TZM1026ButtonType, TZM1026Component

TYPES = {
    "enroll": "ENROLL",
    "match": "MATCH",
    "cancel": "CANCEL",
    "delete": "DELETE",
    "delete_all": "DELETE_ALL",
    "refresh": "REFRESH",
    "unused_id": "UNUSED_ID",
    "set_baudrate": "SET_BAUDRATE",
    "get_role": "GET_ROLE",
    "confirm_delete": "CONFIRM_DELETE",
}

CONFIG_SCHEMA = button.button_schema(TZM1026Button).extend(
    {
        cv.Required(CONF_TZM1026_ID): cv.use_id(TZM1026Component),
        cv.Required(CONF_TYPE): cv.one_of(*TYPES, lower=True),
    }
)


async def to_code(config):
    parent = await cg.get_variable(config[CONF_TZM1026_ID])
    # button.new_button() chi nhan (config) - tu tao Pvariable roi
    # register_button() rieng vi constructor can them (parent, type).
    var = cg.new_Pvariable(config[CONF_ID], parent, getattr(TZM1026ButtonType, TYPES[config[CONF_TYPE]]))
    await button.register_button(var, config)
