"""
💬 TALK TO ARIA — the agent demo

The finale tab. Everything else taught the *parts*; this shows ARIA as
a whole — an AI agent that reasons, picks the right sense for the job,
and uses it.

What this tab teaches (AI-901):
• What an AI agent is (vs a plain chatbot)
• Tool / function calling — how an LLM invokes external services
• Streaming responses
• Speech-to-text input (you can literally talk to ARIA)
• Multi-modal input (drop an image, ARIA's Eyes describe it)

How it works:
1. You type or speak a message
2. ARIA's Brain decides whether it needs a sense (Eyes / Ears /
   Reading / Language) — that's the tool-call decision
3. If yes, ARIA invokes the sense (mocked or live)
4. ARIA reads the tool result and streams a final answer

Demo mode: even without an LLM, the chat works — keyword routing
simulates the agent behaviour so the class flow is preserved.
"""
import json
import time
import streamlit as st

from utils.styles import sense_header, concept_box, ACCENT, SENSES
from utils.config import (
    is_brain_live, is_eyes_live, is_ears_live,
    is_reading_live, is_language_live,
)
from utils.llm import available_providers, chat
# Reuse the same mocks the per-sense tabs use, so the story stays consistent
from tabs.eyes import _pick_mock as eyes_mock
from tabs.language import _mock_analyze as language_mock
from tabs.reading import _MOCK_INVOICE as reading_invoice_mock
from tabs.ears import _MOCK_TRANSCRIPTS as ears_transcripts_mock


# ─── Tool definitions exposed to the LLM ─────────────────────────────────
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "use_eyes_sense",
            "description": (
                "Use the Eyes sense (Azure AI Vision) to look at an image "
                "the user has shared. Returns caption, tags, objects, and "
                "any text found in the image. Call this when the user "
                "uploaded an image or asks ARIA to look, see, identify, "
                "or describe a picture."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "what_to_look_for": {
                        "type": "string",
                        "description": "Short note about what the user wants noticed.",
                    }
                },
                "required": ["what_to_look_for"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "use_reading_sense",
            "description": (
                "Use the Reading sense (Azure AI Document Intelligence) "
                "to extract structured fields from an invoice, receipt, "
                "or shipping document. Call this when the user mentions "
                "an invoice, receipt, bill, document, paperwork, or asks "
                "to extract fields from a document."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "document_type": {
                        "type": "string",
                        "enum": ["invoice", "receipt", "shipping"],
                        "description": "What kind of document to analyze.",
                    }
                },
                "required": ["document_type"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "use_language_sense",
            "description": (
                "Use the Language sense (Azure AI Language) to analyze "
                "text for sentiment, key phrases, named entities, and "
                "language. Call this when the user shares an email, "
                "message, review, or any text and wants to understand "
                "tone / topic / entities."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "The text to analyze.",
                    }
                },
                "required": ["text"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "use_ears_sense",
            "description": (
                "Use the Ears sense (Azure AI Speech) to transcribe "
                "spoken audio that the user recorded or uploaded. Call "
                "this when there is audio attached to the conversation."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "audio_label": {
                        "type": "string",
                        "description": "Identifier for the audio clip.",
                    }
                },
                "required": ["audio_label"],
            },
        },
    },
]


# ─── Tool executor — calls the same mock functions the per-sense tabs use ─
def _execute_tool(name: str, args: dict, ctx: dict) -> str:
    """
    Run a tool call. Returns a string the LLM will read as the tool result.
    `ctx` holds any sticky state — most importantly the last uploaded
    image / audio file so ARIA can act on them.
    """
    if name == "use_eyes_sense":
        # In a real build we'd run live Azure Vision here. For the demo
        # we return the mock that matches whatever image the user
        # uploaded (or a sensible default).
        topic = ctx.get("last_image_topic") or "warehouse"
        result = eyes_mock(topic)
        return json.dumps({
            "caption": result["caption"],
            "tags": [t for t, _ in result["tags"][:6]],
            "objects": [o["label"] for o in result["objects"]],
            "text_in_image": result["ocr"],
        })

    if name == "use_reading_sense":
        fields = {k: v[0] for k, v in reading_invoice_mock["fields"].items()}
        return json.dumps({
            "doc_type": args.get("document_type", "invoice"),
            "fields": fields,
            "line_items": reading_invoice_mock["line_items"],
        })

    if name == "use_language_sense":
        text = args.get("text", "")
        analysis = language_mock(text)
        return json.dumps({
            "language": analysis["language"][0],
            "sentiment": analysis["sentiment_label"],
            "sentiment_scores": analysis["sentiment_scores"],
            "key_phrases": analysis["key_phrases"],
            "entities": [
                {"text": e["text"], "category": e["category"]}
                for e in analysis["entities"]
            ],
        })

    if name == "use_ears_sense":
        transcript = ears_transcripts_mock[0]
        return json.dumps({
            "transcript": transcript["text"],
            "language": transcript["language"],
            "duration_sec": transcript["duration_sec"],
        })

    return json.dumps({"error": f"Unknown tool: {name}"})


# ─── Demo-mode agent (no LLM) ────────────────────────────────────────────
# Keyword-based router so the chat works fully offline. The class
# narrative still holds because the same mocks fire.
def _demo_agent_reply(user_message: str, ctx: dict) -> tuple[list[dict], str]:
    """Return (tool_invocations, final_text) — tool_invocations is a list
       of {"sense": "...", "result": "..."} the UI will render."""
    msg = user_message.lower()
    tool_invocations = []

    if any(w in msg for w in ["picture", "image", "photo", "look", "see ", "container photo"]) \
            or ctx.get("has_image"):
        result = eyes_mock(ctx.get("last_image_topic") or "warehouse")
        tool_invocations.append({"sense": "eyes", "result": result})

    if any(w in msg for w in ["invoice", "receipt", "document", "bill", "paperwork"]):
        tool_invocations.append({"sense": "reading", "result": reading_invoice_mock})

    if any(w in msg for w in ["email", "feedback", "review", "complaint", "sentiment", "angry"]) \
            and len(user_message) > 60:
        tool_invocations.append({
            "sense": "language",
            "result": language_mock(user_message),
        })

    if ctx.get("has_audio"):
        tool_invocations.append({
            "sense": "ears",
            "result": ears_transcripts_mock[0],
        })

    # Compose a coherent reply from whatever fired
    if not tool_invocations:
        # Pure chat
        if "hello" in msg or "hi " in msg or msg.strip() in {"hi", "hello"}:
            return [], ("Hello — I'm ARIA. I have five senses I can use: "
                       "Eyes, Ears, Reading, Language, and my own Brain. "
                       "Try uploading an image, pasting an email, or asking "
                       "me about a shipment.")
        if "who" in msg and "you" in msg:
            return [], ("I'm ARIA — Adaptive Reasoning & Intelligence Agent — "
                       "the AI assistant for Contoso Logistics. I'm not "
                       "just a chatbot: I can *invoke* my senses to look "
                       "at images, read documents, listen to calls, or "
                       "understand text.")
        if any(w in msg for w in ["shipment", "con-4471", "container", "trace"]):
            return [], ("To trace a shipment I'd normally call my Reading "
                       "sense on the bill-of-lading. Do you have the "
                       "document handy? You can paste the invoice text or "
                       "upload the PDF.")
        return [], ("*(Demo mode reply.)* I'd send this to my Brain in "
                   "live mode. Try adding `GROQ_API_KEY` to `.env` for a "
                   "free real-LLM upgrade.")

    # Synthesize a response from tool outputs
    parts = ["Here's what I found using my senses:\n"]
    for inv in tool_invocations:
        s = inv["sense"]
        r = inv["result"]
        if s == "eyes":
            parts.append(
                f"\n**👁️ Eyes:** I see *{r['caption']}* "
                f"({r['caption_confidence']:.0%} confident). "
                f"Objects detected: {', '.join(o['label'] for o in r['objects'])}. "
                + (f"Text in image: {', '.join(r['ocr'])}." if r['ocr'] else "")
            )
        elif s == "reading":
            f = r["fields"]
            parts.append(
                f"\n**📖 Reading:** This is an invoice from "
                f"**{f['VendorName'][0]}** to **{f['CustomerName'][0]}** "
                f"for **{f['InvoiceTotal'][0]}**, due {f['DueDate'][0]}."
            )
        elif s == "language":
            parts.append(
                f"\n**💬 Language:** Sentiment is **{r['sentiment_label']}**. "
                f"Key entities: "
                f"{', '.join(e['text'] for e in r['entities'][:4])}."
            )
        elif s == "ears":
            parts.append(
                f"\n**👂 Ears:** I transcribed the call — "
                f"*\"{r['text'][:120]}…\"*"
            )

    parts.append("\n\nWhat would you like me to do next?")
    return tool_invocations, "".join(parts)


# ─── Streamlit UI ────────────────────────────────────────────────────────
SYSTEM_PROMPT = (
    "You are ARIA — Adaptive Reasoning & Intelligence Agent — the AI assistant "
    "for Contoso Logistics. You have five senses available as tools:\n"
    "• Eyes (Computer Vision)\n"
    "• Ears (Speech-to-Text)\n"
    "• Reading (Document Intelligence)\n"
    "• Language (NLP)\n"
    "Your Brain (the LLM) is for reasoning. When the user mentions an image, "
    "document, audio, or email, INVOKE the matching tool — don't just talk "
    "about it. After getting tool results, give the user a clear, concise "
    "summary in plain English. Mention which sense you used."
)


def _init_state():
    st.session_state.setdefault("aria_messages", [])
    st.session_state.setdefault("aria_image", None)
    st.session_state.setdefault("aria_image_topic", None)
    st.session_state.setdefault("aria_audio", None)


def render():
    live = is_brain_live()
    sense_header_subtitle = "Chat — ARIA orchestrates her senses"
    # Custom header (instead of sense_header) since this isn't one of the 5
    st.markdown(
        f"""
        <h2 style="margin-bottom:4px;">
            💬 Talk to ARIA
            <span class="mode-pill {'live' if live else 'demo'}">
                {'● LIVE on ' + (available_providers()[0].name if available_providers() else 'Azure')
                 if live else '◐ DEMO MODE'}
            </span>
        </h2>
        <p style="color:#605E5C; margin-top:0;">
            The agent demo — ARIA chooses which sense to use and acts on it.
        </p>
        """,
        unsafe_allow_html=True,
    )

    _init_state()

    concept_box(
        "What you're about to see",
        "A regular chatbot just talks back. <b>ARIA is an AI agent</b> — "
        "her Brain decides whether to <b>invoke a tool</b> (one of her "
        "four other senses) before replying. Watch the <code>🔧 Tool "
        "call</code> blocks below the chat — that's the agent pattern "
        "the AI-901 exam now explicitly tests.",
    )

    # ── Attachments column ─────────────────────────────────────────────
    with st.expander("📎 Attach something (optional — image, audio, or text)"):
        att_c1, att_c2 = st.columns(2)
        with att_c1:
            img = st.file_uploader(
                "Image (ARIA's Eyes will analyze)",
                type=["jpg", "jpeg", "png"],
                key="aria_image_uploader",
            )
            sample_img = st.selectbox(
                "…or pick a sample",
                ["—", "Warehouse", "Container"],
                key="aria_image_sample",
            )
            if img:
                st.session_state["aria_image"] = img
                st.session_state["aria_image_topic"] = "uploaded"
                st.image(img, width=200)
            elif sample_img != "—":
                st.session_state["aria_image"] = sample_img
                st.session_state["aria_image_topic"] = sample_img.lower()
                st.caption(f"📷 Sample: {sample_img}")

        with att_c2:
            audio = st.audio_input("Record audio (ARIA's Ears will transcribe)")
            if audio:
                st.session_state["aria_audio"] = audio
                st.caption("🎤 Audio captured — ARIA will transcribe on next message.")

    # ── Render conversation history ────────────────────────────────────
    for m in st.session_state["aria_messages"]:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
            for inv in m.get("tool_invocations", []):
                _render_tool_block(inv)

    # ── New message input ──────────────────────────────────────────────
    user_msg = st.chat_input("Ask ARIA anything…")
    if user_msg:
        _handle_user_message(user_msg, live)

    # ── Footer: reset + code panel + exam takeaway ─────────────────────
    bc1, bc2 = st.columns([1, 5])
    with bc1:
        if st.button("🗑️ Clear chat"):
            st.session_state["aria_messages"] = []
            st.session_state["aria_image"] = None
            st.session_state["aria_audio"] = None
            st.rerun()

    with st.expander("📝 The code behind ARIA the agent (tool calling)"):
        st.code(
            '''# Step 1 — define the senses ARIA can call as tools
TOOLS = [{
    "type": "function",
    "function": {
        "name": "use_eyes_sense",
        "description": "Analyze an image with Azure AI Vision",
        "parameters": {
            "type": "object",
            "properties": {
                "what_to_look_for": {"type": "string"}
            },
            "required": ["what_to_look_for"],
        },
    },
}]

# Step 2 — first call: let the LLM decide whether to invoke a tool
response = client.chat.completions.create(
    model    = "gpt-4o-mini",
    messages = [system_msg, user_msg],
    tools    = TOOLS,
    tool_choice = "auto",
)
msg = response.choices[0].message

# Step 3 — if it chose a tool, run it and feed the result back
if msg.tool_calls:
    tc = msg.tool_calls[0]
    tool_result = run_sense(tc.function.name, json.loads(tc.function.arguments))
    follow_up = client.chat.completions.create(
        model    = "gpt-4o-mini",
        messages = [system_msg, user_msg, msg,
                    {"role": "tool",
                     "tool_call_id": tc.id,
                     "content": tool_result}],
    )
    print(follow_up.choices[0].message.content)
else:
    print(msg.content)
''',
            language="python",
        )

    concept_box(
        "AI-901 takeaway",
        "An <b>AI agent</b> is an LLM augmented with <b>tools</b> it can "
        "decide to call. The agent pattern shows up explicitly on the new "
        "AI-901 syllabus under <b>Generative AI and agents</b>. Expect "
        "questions like: <i>what's the difference between a chatbot and "
        "an agent?</i> and <i>what mechanism lets an LLM invoke an "
        "external service?</i> Answer: function/tool calling.",
    )


# ─── Helpers ─────────────────────────────────────────────────────────────
def _render_tool_block(inv: dict):
    """Render a single tool-call block under an assistant message."""
    sense_key = inv["sense"]
    s = SENSES.get(sense_key, {"emoji": "🔧", "name": sense_key,
                                "subtitle": "", "azure": "", "color": ACCENT})
    with st.expander(f"🔧  Tool call · {s['emoji']} {s['name']} sense  "
                     f"·  {s['azure']}", expanded=False):
        st.json(inv.get("result_preview", inv.get("result")), expanded=False)


def _handle_user_message(user_msg: str, live: bool):
    """Add the user message, run the agent, append the assistant reply."""
    # Echo the user message
    st.session_state["aria_messages"].append(
        {"role": "user", "content": user_msg}
    )
    with st.chat_message("user"):
        st.markdown(user_msg)

    ctx = {
        "has_image": st.session_state.get("aria_image") is not None,
        "has_audio": st.session_state.get("aria_audio") is not None,
        "last_image_topic": st.session_state.get("aria_image_topic"),
    }

    with st.chat_message("assistant"):
        placeholder = st.empty()
        placeholder.markdown("_ARIA is thinking…_")

        if live:
            try:
                reply_text, tool_invocations = _run_live_agent(user_msg, ctx)
            except Exception as e:
                st.error(f"Live agent call failed: {e}")
                tool_invocations, reply_text = _demo_agent_reply(user_msg, ctx)
        else:
            time.sleep(0.4)
            tool_invocations, reply_text = _demo_agent_reply(user_msg, ctx)

        placeholder.markdown(reply_text)
        # Stash + render tool blocks
        normalized = []
        for inv in tool_invocations:
            normalized.append({
                "sense": inv["sense"],
                "result_preview": _shrink_for_display(inv["result"]),
            })
            _render_tool_block(normalized[-1])

    st.session_state["aria_messages"].append({
        "role": "assistant",
        "content": reply_text,
        "tool_invocations": normalized,
    })

    # Audio is one-shot — clear after consumption
    st.session_state["aria_audio"] = None


def _shrink_for_display(result):
    """Trim noisy fields so the tool-call expander looks clean in class."""
    if isinstance(result, dict):
        return {k: (v if not isinstance(v, list) else v[:5])
                for k, v in result.items() if k not in ("raw_text_preview",)}
    return result


def _run_live_agent(user_msg: str, ctx: dict) -> tuple[str, list[dict]]:
    """Two-step tool-calling flow with whatever LLM is live."""
    provider = available_providers()[0]
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for m in st.session_state["aria_messages"][:-1]:
        messages.append({"role": m["role"], "content": m["content"]})
    # Add cues about attachments so the model picks the right tool
    user_content = user_msg
    if ctx["has_image"]:
        user_content += "\n\n[The user has attached an image.]"
    if ctx["has_audio"]:
        user_content += "\n\n[The user has attached an audio recording.]"
    messages.append({"role": "user", "content": user_content})

    # ── First call: decide whether to invoke a tool ──
    first = chat(messages, provider, tools=TOOLS, max_tokens=400)
    tool_invocations: list[dict] = []

    if not first["tool_calls"]:
        # No tool needed — pure chat
        return first["text"] or "(no response)", []

    # ── Execute every tool the model asked for ──
    assistant_msg = {
        "role": "assistant",
        "content": first["text"] or "",
        "tool_calls": [
            {"id": tc["id"], "type": "function",
             "function": {"name": tc["name"], "arguments": tc["arguments"]}}
            for tc in first["tool_calls"]
        ],
    }
    messages.append(assistant_msg)

    for tc in first["tool_calls"]:
        try:
            args = json.loads(tc["arguments"]) if tc["arguments"] else {}
        except json.JSONDecodeError:
            args = {}
        result_str = _execute_tool(tc["name"], args, ctx)
        sense_key = tc["name"].replace("use_", "").replace("_sense", "")
        tool_invocations.append({
            "sense": sense_key,
            "result": json.loads(result_str) if result_str.startswith("{") else result_str,
        })
        messages.append({
            "role": "tool",
            "tool_call_id": tc["id"],
            "content": result_str,
        })

    # ── Second call: model writes the final answer using tool results ──
    final = chat(messages, provider, max_tokens=500)
    return final["text"] or "(no follow-up)", tool_invocations
