"""
ARIA — Configuration & Mode Detection.

Each sense runs LIVE when its credentials are set, otherwise DEMO.

The BRAIN is special: it can be powered by any one of three providers
(Azure OpenAI / OpenAI / Groq) — see utils/llm.py for the priority logic.
Brain is "live" if *any* of those three is configured.

The other four senses are still Azure-only (Vision, Speech, Doc
Intelligence, Language) since they have no easy open-source equivalent
in a single API.
"""
import os
from dotenv import load_dotenv

load_dotenv()


def _get(key: str) -> str:
    val = (os.getenv(key) or "").strip()
    if val.upper().startswith("YOUR_") or val == "":
        return ""
    return val


# ─── Per-sense credential bundles ────────────────────────────────────────
def eyes_config() -> dict:
    return {
        "endpoint": _get("AZURE_VISION_ENDPOINT"),
        "key":      _get("AZURE_VISION_KEY"),
    }


def ears_config() -> dict:
    return {
        "key":    _get("AZURE_SPEECH_KEY"),
        "region": _get("AZURE_SPEECH_REGION") or "eastus",
    }


def reading_config() -> dict:
    return {
        "endpoint": _get("AZURE_DOCINTEL_ENDPOINT"),
        "key":      _get("AZURE_DOCINTEL_KEY"),
    }


def language_config() -> dict:
    return {
        "endpoint": _get("AZURE_LANGUAGE_ENDPOINT"),
        "key":      _get("AZURE_LANGUAGE_KEY"),
    }


# ─── "Is this sense live?" checks ────────────────────────────────────────
def is_brain_live() -> bool:
    """Brain is live if ANY supported LLM provider is configured."""
    from utils.llm import available_providers
    return bool(available_providers())


def is_eyes_live() -> bool:
    c = eyes_config()
    return bool(c["endpoint"] and c["key"])


def is_ears_live() -> bool:
    c = ears_config()
    return bool(c["key"] and c["region"])


def is_reading_live() -> bool:
    c = reading_config()
    return bool(c["endpoint"] and c["key"])


def is_language_live() -> bool:
    c = language_config()
    return bool(c["endpoint"] and c["key"])


def live_status_summary() -> dict:
    return {
        "brain":    is_brain_live(),
        "eyes":     is_eyes_live(),
        "ears":     is_ears_live(),
        "reading":  is_reading_live(),
        "language": is_language_live(),
    }


# ─── Back-compat shim: existing brain.py imported brain_config ──────────
# Kept so the older Azure-only code path still has its values available.
def brain_config() -> dict:
    return {
        "endpoint":     _get("AZURE_OPENAI_ENDPOINT"),
        "key":          _get("AZURE_OPENAI_KEY"),
        "deployment":   _get("AZURE_OPENAI_DEPLOYMENT") or "gpt-4o-mini",
        "api_version":  _get("AZURE_OPENAI_API_VERSION") or "2024-08-01-preview",
    }
