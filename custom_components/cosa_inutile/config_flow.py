"""Config flow per l'integrazione Cosa Inutile."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    AVAILABLE_MODELS,
    CONF_API_KEY,
    CONF_MODEL,
    CONF_PROMPT,
    DEFAULT_MODEL,
    DEFAULT_PROMPT,
    DOMAIN,
)


def _model_selector() -> selector.SelectSelector:
    """Selector a menu per il modello Gemini (con valore personalizzabile)."""
    return selector.SelectSelector(
        selector.SelectSelectorConfig(
            options=AVAILABLE_MODELS,
            custom_value=True,
            mode=selector.SelectSelectorMode.DROPDOWN,
        )
    )


def _prompt_selector() -> selector.TextSelector:
    """Selector multilinea per il prompt di sistema."""
    return selector.TextSelector(selector.TextSelectorConfig(multiline=True))


def _build_user_schema(defaults: dict[str, Any] | None = None) -> vol.Schema:
    """Costruisce lo schema per la configurazione iniziale."""
    values = defaults or {}
    return vol.Schema(
        {
            vol.Required(CONF_API_KEY, default=values.get(CONF_API_KEY, "")): selector.TextSelector(
                selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
            ),
            vol.Required(CONF_MODEL, default=values.get(CONF_MODEL, DEFAULT_MODEL)): _model_selector(),
            vol.Optional(CONF_PROMPT, default=values.get(CONF_PROMPT, DEFAULT_PROMPT)): _prompt_selector(),
        }
    )


def _build_options_schema(current_model: str, current_prompt: str) -> vol.Schema:
    """Costruisce lo schema per la modifica delle opzioni."""
    return vol.Schema(
        {
            vol.Required(CONF_MODEL, default=current_model): _model_selector(),
            vol.Optional(CONF_PROMPT, default=current_prompt): _prompt_selector(),
        }
    )


class CosaInutileConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Config flow grafico per Cosa Inutile."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Gestisce il passaggio iniziale di configurazione."""
        errors: dict[str, str] = {}

        if user_input is not None:
            api_key = user_input[CONF_API_KEY].strip()
            model = user_input[CONF_MODEL].strip() or DEFAULT_MODEL
            prompt = user_input.get(CONF_PROMPT, "").strip()

            if not api_key:
                errors[CONF_API_KEY] = "invalid_api_key"
            else:
                return self.async_create_entry(
                    title="Cosa Inutile",
                    data={
                        CONF_API_KEY: api_key,
                        CONF_MODEL: model,
                        CONF_PROMPT: prompt,
                    },
                )

        return self.async_show_form(
            step_id="user",
            data_schema=_build_user_schema(user_input),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> CosaInutileOptionsFlow:
        """Restituisce l'options flow per modificare modello e prompt."""
        return CosaInutileOptionsFlow()


class CosaInutileOptionsFlow(config_entries.OptionsFlow):
    """Gestione delle opzioni per Cosa Inutile."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Permette di modificare modello e prompt di sistema."""
        if user_input is not None:
            return self.async_create_entry(
                title="",
                data={
                    CONF_MODEL: user_input[CONF_MODEL].strip() or DEFAULT_MODEL,
                    CONF_PROMPT: user_input.get(CONF_PROMPT, "").strip(),
                },
            )

        current_model = self.config_entry.options.get(
            CONF_MODEL,
            self.config_entry.data.get(CONF_MODEL, DEFAULT_MODEL),
        )
        current_prompt = self.config_entry.options.get(
            CONF_PROMPT,
            self.config_entry.data.get(CONF_PROMPT, DEFAULT_PROMPT),
        )

        return self.async_show_form(
            step_id="init",
            data_schema=_build_options_schema(current_model, current_prompt),
        )
