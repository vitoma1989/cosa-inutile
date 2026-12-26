"""Piattaforma conversation per Cosa Inutile."""

from __future__ import annotations

import logging
from typing import Literal

from google import genai
from google.genai import types
from homeassistant.components import conversation
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import MATCH_ALL
from homeassistant.core import HomeAssistant
from homeassistant.helpers import intent
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    CONF_API_KEY,
    CONF_MODEL,
    CONF_PROMPT,
    DEFAULT_MODEL,
    DEFAULT_PROMPT,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Registra l'entità ConversationEntity per la config entry."""
    async_add_entities([CosaInutileConversationEntity(config_entry)])


def _generate_reply(
    api_key: str,
    model: str,
    system_prompt: str,
    user_text: str,
) -> str:
    """Esegue la chiamata sincrona a Gemini (invocata in executor thread).

    Invia esclusivamente il prompt di sistema e il messaggio dell'utente,
    senza allegare entità o stato di Home Assistant.
    """
    config = (
        types.GenerateContentConfig(system_instruction=system_prompt)
        if system_prompt
        else None
    )
    with genai.Client(api_key=api_key) as client:
        response = client.models.generate_content(
            model=model,
            contents=user_text,
            config=config,
        )
    return (response.text or "").strip()


class CosaInutileConversationEntity(conversation.ConversationEntity):
    """Entità conversazionale minimale basata su Google Gemini."""

    _attr_has_entity_name = True
    _attr_name = None

    def __init__(self, entry: ConfigEntry) -> None:
        """Inizializza l'entità dalla config entry."""
        self._entry = entry
        self._attr_unique_id = entry.entry_id
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": entry.title or "Cosa Inutile",
            "manufacturer": "Google Gemini",
            "model": self._get_option(CONF_MODEL, DEFAULT_MODEL),
        }

    def _get_option(self, key: str, default: str) -> str:
        """Recupera un parametro da options o, in fallback, da data."""
        return str(self._entry.options.get(key, self._entry.data.get(key, default)))

    @property
    def supported_languages(self) -> list[str] | Literal["*"]:
        """Supporta tutte le lingue."""
        return MATCH_ALL

    async def async_process(
        self, user_input: conversation.ConversationInput
    ) -> conversation.ConversationResult:
        """Elabora il messaggio inviando solo system prompt e testo utente."""
        intent_response = intent.IntentResponse(language=user_input.language)

        api_key = self._entry.data[CONF_API_KEY]
        model = self._get_option(CONF_MODEL, DEFAULT_MODEL)
        system_prompt = self._get_option(CONF_PROMPT, DEFAULT_PROMPT).strip()

        try:
            reply = await self.hass.async_add_executor_job(
                _generate_reply,
                api_key,
                model,
                system_prompt,
                user_input.text,
            )
        except Exception as err:  # noqa: BLE001
            _LOGGER.exception("Errore durante la chiamata a Gemini (%s)", model)
            err_msg = str(err)
            if "429" in err_msg or "RESOURCE_EXHAUSTED" in err_msg:
                speech = "Limite richieste raggiunto (errore 429). Riprova tra poco."
            else:
                speech = "Si è verificato un errore durante la richiesta a Gemini."
            intent_response.async_set_error(
                intent.IntentResponseErrorCode.UNKNOWN,
                speech,
            )
            return conversation.ConversationResult(
                response=intent_response,
                conversation_id=user_input.conversation_id,
            )

        if not reply:
            reply = "Non ho ricevuto una risposta valida dal modello."

        intent_response.async_set_speech(reply)
        return conversation.ConversationResult(
            response=intent_response,
            conversation_id=user_input.conversation_id,
        )
