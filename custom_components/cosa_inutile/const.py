"""Costanti per l'integrazione Cosa Inutile."""

DOMAIN = "cosa_inutile"

CONF_API_KEY = "api_key"
CONF_MODEL = "model"
CONF_PROMPT = "prompt"

DEFAULT_MODEL = "gemini-2.5-flash"
DEFAULT_PROMPT = (
    "Sei un assistente essenziale integrato in Home Assistant. "
    "Rispondi in modo chiaro, conciso e in italiano."
)

AVAILABLE_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.5-pro",
]
