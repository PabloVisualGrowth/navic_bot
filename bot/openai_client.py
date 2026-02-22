"""
OpenAI integration.

Wraps the Chat Completions API with:
- Lazy singleton client (initialised once from OPENAI_API_KEY env var)
- Graceful degradation when the key is missing
- Error handling that never propagates exceptions to callers
"""

import logging
import os

import openai

log = logging.getLogger(__name__)

# Model can be overridden via env var (e.g. gpt-4o, gpt-3.5-turbo)
_DEFAULT_MODEL = "gpt-4o-mini"

_client: openai.AsyncOpenAI | None = None


def _get_client() -> openai.AsyncOpenAI | None:
    """Return a cached AsyncOpenAI client, or None if the key is not set."""
    global _client
    if _client is None:
        key = os.environ.get("OPENAI_API_KEY", "")
        if not key:
            log.warning("OPENAI_API_KEY not set — OpenAI features are disabled.")
            return None
        _client = openai.AsyncOpenAI(api_key=key)
        model = os.environ.get("OPENAI_MODEL", _DEFAULT_MODEL)
        log.info("OpenAI client initialised (model: %s).", model)
    return _client


async def ask(question: str) -> str:
    """Send *question* to OpenAI and return the reply text.

    Returns a user-friendly error message instead of raising on failure.
    """
    client = _get_client()
    if client is None:
        return (
            "El asistente de IA no está disponible.\n"
            "El administrador debe configurar OPENAI_API_KEY."
        )

    model = os.environ.get("OPENAI_MODEL", _DEFAULT_MODEL)
    try:
        response = await client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": question}],
            max_tokens=1024,
        )
        return response.choices[0].message.content.strip()
    except openai.OpenAIError as exc:
        log.error("OpenAI API error: %s", exc)
        return "Lo siento, hubo un error al contactar con el asistente. Inténtalo de nuevo."
