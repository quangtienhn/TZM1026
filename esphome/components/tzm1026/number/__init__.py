import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.components import number
from esphome.const import CONF_ID

from .. import CONF_TZM1026_ID, CONF_TYPE, TZM1026Component, TZM1026Number, TZM1026NumberType

CONF_MIN_VALUE = "min_value"
CONF_MAX_VALUE = "max_value"
CONF_STEP = "step"

# Gia tri min/max/step mac dinh cho tung loai number - nguoi dung co the tu
# ghi de bang min_value/max_value/step trong YAML neu can (vd gioi han bot
# pham vi enroll_id).
RANGES = {
    "enroll_id": (0.0, 224.0, 1.0),
    "enroll_role": (0.0, 255.0, 1.0),
    "delete_id": (1.0, 224.0, 1.0),
    "delete_role": (0.0, 255.0, 1.0),
    "match_role": (0.0, 255.0, 1.0),
    "baud_rate_id": (1.0, 5.0, 1.0),
    "role_query_id": (1.0, 224.0, 1.0),
}

CONFIG_SCHEMA = number.number_schema(TZM1026Number).extend(
    {
        cv.Required(CONF_TZM1026_ID): cv.use_id(TZM1026Component),
        cv.Required(CONF_TYPE): cv.one_of(*RANGES, lower=True),
        cv.Optional(CONF_MIN_VALUE): cv.float_,
        cv.Optional(CONF_MAX_VALUE): cv.float_,
        cv.Optional(CONF_STEP): cv.All(cv.float_, cv.Range(min=0.000001)),
    }
)


def _range_for(config):
    default_min, default_max, default_step = RANGES[config[CONF_TYPE]]
    return (
        config.get(CONF_MIN_VALUE, default_min),
        config.get(CONF_MAX_VALUE, default_max),
        config.get(CONF_STEP, default_step),
    )


def _validate_range(config):
    min_value, max_value, step = _range_for(config)
    if min_value >= max_value:
        raise cv.Invalid("min_value must be smaller than max_value")
    if step <= 0:
        raise cv.Invalid("step must be greater than zero")
    return config


CONFIG_SCHEMA = cv.All(CONFIG_SCHEMA, _validate_range)


async def to_code(config):
    parent = await cg.get_variable(config[CONF_TZM1026_ID])
    min_value, max_value, step = _range_for(config)
    # number.new_number() chi nhan (config, *, min_value, max_value, step) va
    # tu goi cg.new_Pvariable(config[CONF_ID]) KHONG tham so - trong khi
    # TZM1026Number can constructor (parent, type). Vi vay phai tu tao
    # Pvariable roi goi register_number() rieng (register_number la ham nhan
    # them min_value/max_value/step de thiet lap NumberTraits, KHONG tao var).
    var = cg.new_Pvariable(config[CONF_ID], parent, getattr(TZM1026NumberType, config[CONF_TYPE].upper()))
    await number.register_number(var, config, min_value=min_value, max_value=max_value, step=step)
    if config[CONF_TYPE] == "enroll_id":
        # De component co the publish_state() nguoc lai entity nay khi tu
        # dong gan unused_id luc bam Enroll ma chua chon ID (xem tzm1026.cpp).
        cg.add(parent.set_enroll_id_number_entity(var))
