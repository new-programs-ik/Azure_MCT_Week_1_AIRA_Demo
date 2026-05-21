"""
🧠 BRAIN — Generative AI

Works with three providers — Azure OpenAI / OpenAI / Groq — all behind
the same OpenAI-compatible SDK. The big teaching point: *the code is
identical for all three providers*, only the client constructor changes.

What this tab teaches (AI-901):
• Tokens, context window, temperature, top-p
• System / user / assistant messages
• Streaming vs non-streaming
• Why the OpenAI API became the de-facto standard
"""
import time
import streamlit as st

from utils.styles import sense_header, concept_box, ACCENT
from utils.config import is_brain_live
from utils.llm import available_providers, get_active_provider, chat, stream


# ─── Mock responses for demo mode ────────────────────────────────────────
_MOCK_RESPONSES = {
    "hello": (
        "Hello! I'm ARIA — Adaptive Reasoning & Intelligence Agent. "
        "I'm the Brain of a five-sense AI system. I can think, plan, "
        "and use my other senses (Eyes, Ears, Reading, Language) when "
        "I need them. What would you like to explore today?"
    ),
    "what is a token": (
        "A token is the smallest piece of text a language model works "
        "with. It's usually a word, part of a word, or a punctuation "
        "mark — not exactly a character and not exactly a word. The "
        "sentence \"ARIA is learning.\" is about 5 tokens. Models charge "
        "you by tokens in AND tokens out, and every model has a maximum "
        "number of tokens it can see at once — that limit is called the "
        "**context window**."
    ),
    "temperature": (
        "Temperature controls how random my next-token choice is. "
        "At temperature = 0, I always pick the single most likely next "
        "token — very predictable, good for facts and code. At "
        "temperature = 1, I sample more freely — good for creative "
        "writing. Above 1 things get weird fast."
    ),
    "shipment": (
        "Got it — I'll trace shipment CON-4471. Here's what I'd do:\n\n"
        "1. **Reading** sense → pull the bill-of-lading PDF and extract "
        "the carrier, container ID, and ETA.\n"
        "2. **Language** sense → check the latest customer email for "
        "sentiment and urgency.\n"
        "3. **Eyes** sense → if there's a photo of the cargo, verify "
        "the seal is intact.\n"
        "4. I'll then summarize everything in a short status update."
    ),
}
_DEFAULT_MOCK = (
    "*(Demo mode.)* I understand your prompt. To get a real answer, "
    "add a `GROQ_API_KEY` (free at console.groq.com), `OPENAI_API_KEY`, "
    "or `AZURE_OPENAI_*` keys to `.env` and restart ARIA."
)


def _mock_chat(prompt: str) -> str:
    p = prompt.lower()
    for k, v in _MOCK_RESPONSES.items():
        if k in p:
            return v
    return _DEFAULT_MOCK


# ─── Provider switcher (sidebar widget) ──────────────────────────────────
def _render_provider_picker():
    """If multiple providers are available, let the instructor pick one."""
    providers = available_providers()
    if not providers:
        return None
    if len(providers) == 1:
        return providers[0]

    names = [p.name for p in providers]
    current = st.session_state.get("brain_provider", names[0])
    if current not in names:
        current = names[0]
    pick = st.selectbox(
        "Active provider (Brain)",
        names,
        index=names.index(current),
        key="brain_provider_picker",
        help="Same SDK code works with all three. Switch and re-run the "
             "same prompt to see how Azure / OpenAI / Groq compare.",
    )
    st.session_state["brain_provider"] = pick
    return next(p for p in providers if p.name == pick)


# ─── UI ──────────────────────────────────────────────────────────────────
def render():
    live = is_brain_live()
    sense_header("brain", live)

    # Pick provider (if multiple are available)
    provider = None
    if live:
        with st.container(border=True):
            st.markdown("##### ⚡ Active LLM provider")
            provider = _render_provider_picker()
            if provider:
                st.markdown(
                    f"<span style='background:{provider.badge_color}; "
                    f"color:white; padding:3px 10px; border-radius:12px; "
                    f"font-size:0.85rem; font-weight:600;'>"
                    f"{provider.name}</span>"
                    f"&nbsp;&nbsp;<code>{provider.model}</code>"
                    f"<br><span style='color:#605E5C; font-size:0.85rem;'>"
                    f"{provider.note}</span>",
                    unsafe_allow_html=True,
                )

    concept_box(
        "What you're about to see",
        "ARIA's Brain is a <b>Large Language Model</b> — it predicts the "
        "next most likely <b>token</b> given everything that came before. "
        "We send it a <b>system message</b> (who ARIA is), a <b>user "
        "message</b> (your prompt), and tune <b>temperature</b> and "
        "<b>top-p</b> to control how creative the answer gets.",
    )

    # ── Prompt anatomy & parameters ────────────────────────────────────
    with st.expander("⚙️ Prompt anatomy & model parameters", expanded=True):
        system_prompt = st.text_area(
            "System message (who ARIA is)",
            value=(
                "You are ARIA — Adaptive Reasoning & Intelligence Agent. "
                "You are the brain of a 5-sense AI system at Contoso "
                "Logistics. Be clear, concise, and helpful. When relevant, "
                "mention which of your senses (Eyes, Ears, Reading, "
                "Language) you would use."
            ),
            height=100,
            help="The system message sets ARIA's personality and rules. "
                 "It's sent first and the model treats it as authoritative.",
        )
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            temperature = st.slider("Temperature", 0.0, 2.0, 0.7, 0.1)
        with c2:
            top_p = st.slider("Top-p", 0.1, 1.0, 0.95, 0.05)
        with c3:
            max_tokens = st.slider("Max tokens out", 50, 2000, 400, 50)
        with c4:
            use_streaming = st.toggle("Stream", value=True,
                                       help="Show tokens as they arrive.")

    # ── Quick prompts ──────────────────────────────────────────────────
    st.markdown("##### 🎯 Try a prompt")
    samples = {
        "Greet ARIA":          "Hello ARIA, introduce yourself.",
        "Explain a token":     "What is a token in a language model? Keep it short.",
        "Explain temperature": "What does temperature do? Give one sentence.",
        "Logistics task":      "Trace shipment CON-4471 for me.",
    }
    cols = st.columns(len(samples))
    for i, (label, p_text) in enumerate(samples.items()):
        if cols[i].button(label, use_container_width=True, key=f"brain_s_{i}"):
            st.session_state["brain_prompt"] = p_text

    user_prompt = st.text_area(
        "User message (your prompt)",
        value=st.session_state.get("brain_prompt", "Hello ARIA, introduce yourself."),
        height=100,
    )

    # ── Run ────────────────────────────────────────────────────────────
    if st.button("▶ Ask ARIA's Brain", type="primary"):
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": user_prompt},
        ]

        st.markdown("##### 🗨️ ARIA's reply")
        reply_box = st.empty()

        if live and provider:
            try:
                if use_streaming:
                    # ── Streaming path ──
                    chunks = []
                    for chunk in stream(messages, provider,
                                         temperature=temperature,
                                         top_p=top_p,
                                         max_tokens=max_tokens):
                        chunks.append(chunk)
                        reply_box.markdown(
                            f'<div style="background:#F3F2F1; '
                            f'border-left:4px solid {ACCENT}; '
                            f'padding:14px 18px; border-radius:6px;">'
                            f'{"".join(chunks)}▌</div>',
                            unsafe_allow_html=True,
                        )
                    text = "".join(chunks)
                    reply_box.markdown(
                        f'<div style="background:#F3F2F1; '
                        f'border-left:4px solid {ACCENT}; '
                        f'padding:14px 18px; border-radius:6px;">{text}</div>',
                        unsafe_allow_html=True,
                    )
                    usage = None
                else:
                    # ── Non-streaming path ──
                    with st.spinner("ARIA is thinking..."):
                        result = chat(messages, provider,
                                      temperature=temperature,
                                      top_p=top_p,
                                      max_tokens=max_tokens)
                    reply_box.markdown(
                        f'<div style="background:#F3F2F1; '
                        f'border-left:4px solid {ACCENT}; '
                        f'padding:14px 18px; border-radius:6px;">'
                        f'{result["text"]}</div>',
                        unsafe_allow_html=True,
                    )
                    usage = result["usage"]
            except Exception as e:
                st.error(f"LLM call failed: {e}")
                st.info("Falling back to demo response.")
                text = _mock_chat(user_prompt)
                reply_box.markdown(
                    f'<div style="background:#F3F2F1; '
                    f'border-left:4px solid {ACCENT}; '
                    f'padding:14px 18px; border-radius:6px;">{text}</div>',
                    unsafe_allow_html=True,
                )
                usage = None
        else:
            # ── Demo mode — simulate streaming by character ──
            text = _mock_chat(user_prompt)
            if use_streaming:
                shown = ""
                for ch in text:
                    shown += ch
                    reply_box.markdown(
                        f'<div style="background:#F3F2F1; '
                        f'border-left:4px solid {ACCENT}; '
                        f'padding:14px 18px; border-radius:6px;">{shown}▌</div>',
                        unsafe_allow_html=True,
                    )
                    time.sleep(0.008)
                reply_box.markdown(
                    f'<div style="background:#F3F2F1; '
                    f'border-left:4px solid {ACCENT}; '
                    f'padding:14px 18px; border-radius:6px;">{text}</div>',
                    unsafe_allow_html=True,
                )
            else:
                time.sleep(0.6)
                reply_box.markdown(
                    f'<div style="background:#F3F2F1; '
                    f'border-left:4px solid {ACCENT}; '
                    f'padding:14px 18px; border-radius:6px;">{text}</div>',
                    unsafe_allow_html=True,
                )
            usage = {
                "prompt_tokens": max(len(user_prompt.split()) * 4, 20),
                "completion_tokens": max(len(text.split()) * 4, 20),
            }
            usage["total_tokens"] = usage["prompt_tokens"] + usage["completion_tokens"]

        if usage:
            m1, m2, m3 = st.columns(3)
            m1.metric("Prompt tokens", usage["prompt_tokens"])
            m2.metric("Completion tokens", usage["completion_tokens"])
            m3.metric("Total tokens", usage["total_tokens"])
            st.caption("💡 You pay per token — this is why prompt engineering matters.")

    # ── Code panel ─────────────────────────────────────────────────────
    with st.expander("📝 The code — same SDK, three providers"):
        st.markdown("**Azure OpenAI / Microsoft Foundry** (the AI-901 production target):")
        st.code(
            '''from openai import AzureOpenAI
client = AzureOpenAI(
    azure_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_key        = os.getenv("AZURE_OPENAI_KEY"),
    api_version    = "2024-08-01-preview",
)
model = "gpt-4o-mini"            # your Foundry deployment name''',
            language="python",
        )
        st.markdown("**OpenAI** (the original):")
        st.code(
            '''from openai import OpenAI
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
model = "gpt-4o-mini"''',
            language="python",
        )
        st.markdown("**Groq** (free tier, open-source models):")
        st.code(
            '''from openai import OpenAI
client = OpenAI(
    api_key  = os.getenv("GROQ_API_KEY"),
    base_url = "https://api.groq.com/openai/v1",
)
model = "llama-3.3-70b-versatile"''',
            language="python",
        )
        st.markdown(
            "Once the client is built, **the call is identical** for all three:")
        st.code(
            '''response = client.chat.completions.create(
    model    = model,
    messages = [
        {"role": "system", "content": "You are ARIA, a helpful AI."},
        {"role": "user",   "content": "Trace shipment CON-4471."},
    ],
    temperature = 0.7,
    stream      = True,   # toggle streaming on/off
)
for chunk in response:
    print(chunk.choices[0].delta.content or "", end="", flush=True)''',
            language="python",
        )

    concept_box(
        "AI-901 takeaway",
        "Expect questions on: <b>which message role does what</b> "
        "(system / user / assistant), <b>what temperature controls</b>, "
        "<b>what a context window is</b>, and <b>which Azure service</b> "
        "hosts generative models — answer: <b>Azure OpenAI</b>, "
        "accessed via <b>Microsoft Foundry</b>.",
    )
