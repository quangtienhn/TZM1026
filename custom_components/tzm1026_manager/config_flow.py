"""Config / options flow for TZM1026 Fingerprint Manager."""
from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    CONF_DEVICE_ID,
    CONF_MAX_RECORDS,
    CONF_REQUIRE_ADMIN,
    CONF_RETENTION_DAYS,
    CONF_SHOW_IN_SIDEBAR,
    CONF_SIDEBAR_TITLE,
    DEFAULT_MAX_RECORDS,
    DEFAULT_RETENTION_DAYS,
    DEFAULT_SIDEBAR_TITLE,
    DOMAIN,
    normalize_sidebar_title,
)
from .entities import is_valid_device

_DEVICE_SELECTOR = selector.DeviceSelector(selector.DeviceSelectorConfig(integration="esphome"))


class TZM1026ManagerConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            if not is_valid_device(self.hass, user_input[CONF_DEVICE_ID]):
                errors["base"] = "no_entities"
            else:
                return self.async_create_entry(
                    title="TZM1026 Manager",
                    data={CONF_DEVICE_ID: user_input[CONF_DEVICE_ID]},
                    options={
                        CONF_SHOW_IN_SIDEBAR: True,
                        CONF_SIDEBAR_TITLE: DEFAULT_SIDEBAR_TITLE,
                        CONF_REQUIRE_ADMIN: True,
                    },
                )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required(CONF_DEVICE_ID): _DEVICE_SELECTOR}),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return TZM1026ManagerOptionsFlow()


class TZM1026ManagerOptionsFlow(OptionsFlow):
    """self.config_entry is provided by the base class (HA >= 2024.12)."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        current = {**self.config_entry.data, **self.config_entry.options}

        if user_input is not None:
            if not is_valid_device(self.hass, user_input[CONF_DEVICE_ID]):
                errors["base"] = "no_entities"
            else:
                # Same title rule as ws_set_settings (1–30 chars, whitespace
                # collapsed). The options flow has no dedicated error string,
                # so sanitize instead of rejecting: stored titles always
                # satisfy the rule; config keys and other values are untouched.
                user_input[CONF_SIDEBAR_TITLE] = normalize_sidebar_title(
                    user_input.get(CONF_SIDEBAR_TITLE, "")
                )
                return self.async_create_entry(data=user_input)
            current = {**current, **user_input}

        schema = vol.Schema(
            {
                vol.Required(CONF_DEVICE_ID, default=current.get(CONF_DEVICE_ID)): _DEVICE_SELECTOR,
                vol.Required(
                    CONF_SHOW_IN_SIDEBAR, default=current.get(CONF_SHOW_IN_SIDEBAR, True)
                ): selector.BooleanSelector(),
                vol.Required(
                    CONF_SIDEBAR_TITLE, default=current.get(CONF_SIDEBAR_TITLE, DEFAULT_SIDEBAR_TITLE)
                ): selector.TextSelector(),
                vol.Required(
                    CONF_REQUIRE_ADMIN, default=current.get(CONF_REQUIRE_ADMIN, True)
                ): selector.BooleanSelector(),
                vol.Required(
                    CONF_RETENTION_DAYS, default=current.get(CONF_RETENTION_DAYS, DEFAULT_RETENTION_DAYS)
                ): selector.NumberSelector(selector.NumberSelectorConfig(
                    min=1, max=3650, step=1, mode=selector.NumberSelectorMode.BOX, unit_of_measurement="d")),
                vol.Required(
                    CONF_MAX_RECORDS, default=current.get(CONF_MAX_RECORDS, DEFAULT_MAX_RECORDS)
                ): selector.NumberSelector(selector.NumberSelectorConfig(
                    min=100, max=5000, step=100, mode=selector.NumberSelectorMode.BOX)),
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema, errors=errors)
