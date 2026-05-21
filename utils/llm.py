"""
ARIA — Unified LLM Client.

A thin abstraction over Azure OpenAI / OpenAI / Groq. All three speak the
*same* OpenAI-compatible API, so the SDK code is identical — only the
client constructor differs. That's a deliberate teaching moment for the
class: "swap providers, keep code."

Priority order when multiple providers are configured (highest first):
    1. Azure OpenAI / Microsoft Foundry     → production target for AI-901
    2. OpenAI                               → standard fallback
    3. Groq                                 → free tier, open-source models
    4. None                                 → app stays in DEMO mode

The instructor can override the auto-pick in the sidebar.
"""
import os
from dataclasses import dataclass
from typing import Iterator, Optional


# ─── env helper ──────────────────────────────────────────────────────────
def _env(key: str) -> str:
    v = (os.getenv(key) or "").strip()
    if not v or v.upper().startswith("YOUR_"):
        return ""
    return v


# ─── Provider descriptor ─────────────────────────────────────────────────
@dataclass
class Provider:
    name: str          # "Azure OpenAI" / "OpenAI" / "Groq"
    short: str         # "azure" / "openai" / "groq"
    model: str         # deployment name or model id
    badge_color: str   # hex for UI badge
    note: str          # one-line description for sidebar


def available_providers() -> list[Provider]:
    """Return every provider that has valid credentials in env."""
    out: list[Provider] = []

    if _env("AZURE_OPENAI_ENDPOINT") and _env("AZURE_OPENAI_KEY"):
        out.append(Provider(
            name="Azure OpenAI",
            short="azure",
            model=_env("AZURE_OPENAI_DEPLOYMENT") or "gpt-4o-mini",
            badge_color="#0078D4",
            note="Microsoft Foundry · production target for AI-901",
        ))

    if _env("OPENAI_API_KEY"):
        out.append(Provider(
            name="OpenAI",
            short="openai",
            model=_env("OPENAI_MODEL") or "gpt-4o-mini",
            badge_color="#10A37F",
            note="OpenAI direct · pay-as-you-go",
        ))

    if _env("GROQ_API_KEY"):
        out.append(Provider(
            name="Groq",
            short="groq",
            model=_env("GROQ_MODEL") or "llama-3.3-70b-versatile",
            badge_color="#F55036",
            note="Free tier · open-source models (Llama / Mixtral / Qwen)",
        ))

    return out


def get_active_provider(preferred_short: Optional[str] = None) -> Optional[Provider]:
    """Return the chosen provider, or the highest-priority one available."""
    providers = available_providers()
    if not providers:
        return None
    if preferred_short:
        for p in providers:
            if p.short == preferred_short:
                return p
    return providers[0]


# ─── Build the right SDK client for a provider ───────────────────────────
def build_client(provider: Provider):
    """Returns an instantiated OpenAI-compatible client."""
    from openai import AzureOpenAI, OpenAI

    if provider.short == "azure":
        return AzureOpenAI(
            azure_endpoint=_env("AZURE_OPENAI_ENDPOINT"),
            api_key=_env("AZURE_OPENAI_KEY"),
            api_version=_env("AZURE_OPENAI_API_VERSION") or "2024-08-01-preview",
        )
    if provider.short == "openai":
        return OpenAI(api_key=_env("OPENAI_API_KEY"))
    if provider.short == "groq":
        return OpenAI(
            api_key=_env("GROQ_API_KEY"),
            base_url="https://api.groq.com/openai/v1",
        )
    raise ValueError(f"Unknown provider: {provider.short}")


# ─── High-level chat helpers ─────────────────────────────────────────────
def chat(messages: list[dict], provider: Provider,
         temperature: float = 0.7, top_p: float = 0.95,
         max_tokens: int = 600, tools: Optional[list] = None) -> dict:
    """
    Non-streaming chat. Returns:
        {
          "text": str,
          "tool_calls": list[dict] | None,   # if the model called a tool
          "usage": {"prompt_tokens", "completion_tokens", "total_tokens"},
        }
    """
    client = build_client(provider)
    kwargs = dict(
        model=provider.model,
        messages=messages,
        temperature=temperature,
        top_p=top_p,
        max_tokens=max_tokens,
    )
    if tools:
        kwargs["tools"] = tools
        kwargs["tool_choice"] = "auto"

    resp = client.chat.completions.create(**kwargs)
    msg = resp.choices[0].message
    tool_calls = None
    if msg.tool_calls:
        tool_calls = [
            {
                "id": tc.id,
                "name": tc.function.name,
                "arguments": tc.function.arguments,
            }
            for tc in msg.tool_calls
        ]
    return {
        "text": msg.content or "",
        "tool_calls": tool_calls,
        "usage": {
            "prompt_tokens": resp.usage.prompt_tokens,
            "completion_tokens": resp.usage.completion_tokens,
            "total_tokens": resp.usage.total_tokens,
        },
    }


def stream(messages: list[dict], provider: Provider,
           temperature: float = 0.7, top_p: float = 0.95,
           max_tokens: int = 600) -> Iterator[str]:
    """Yield text chunks as they arrive from the model. Streaming-only.
       (For tool-calling flows, use chat() — streaming + tools is uglier
       than it's worth for a teaching app.)"""
    client = build_client(provider)
    completion = client.chat.completions.create(
        model=provider.model,
        messages=messages,
        temperature=temperature,
        top_p=top_p,
        max_tokens=max_tokens,
        stream=True,
    )
    for chunk in completion:
        if not chunk.choices:
            continue
        delta = chunk.choices[0].delta
        if delta and delta.content:
            yield delta.content
