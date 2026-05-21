"""
💬 LANGUAGE — Natural Language Processing (Azure AI Language)

What this tab teaches (AI-901 alignment):
─────────────────────────────────────────
• Tokenization (split text into model-readable pieces)
• Sentiment analysis (positive / neutral / negative + confidence)
• Key phrase extraction (what's the text really about?)
• Named Entity Recognition — NER (people, places, orgs, products, dates)
• Language detection
• Where NLP fits in the AI-901 service map

In ARIA's body, the Language sense reads text — customer emails,
support tickets, social media — and tells the Brain how the writer
feels and what they're talking about.
"""
import time
import re
import streamlit as st
import pandas as pd

from utils.styles import sense_header, concept_box, DANGER
from utils.config import language_config, is_language_live


# ─── Mock samples ────────────────────────────────────────────────────────
_MOCK_SAMPLES = {
    "Angry customer email": (
        "I am extremely disappointed with Contoso Logistics. Shipment "
        "CON-4471 was supposed to arrive in Mumbai by Monday, May 5th, "
        "and it is now Wednesday with no update. Priya Sharma promised "
        "a callback yesterday — I am still waiting. If this is not "
        "resolved today I will move my business to FedEx."
    ),
    "Happy customer email": (
        "Just wanted to say thank you to the Contoso Logistics team in "
        "Pune. The shipment from Hamburg arrived two days early and the "
        "cold-storage handling was perfect. Special thanks to Rohan "
        "who kept me updated throughout — we will definitely use you "
        "again next quarter."
    ),
    "Mixed feedback": (
        "The delivery itself was fine and the driver was polite, but "
        "the tracking website was broken for most of Tuesday and the "
        "customer service line had a 40-minute wait. Average overall."
    ),
    "Hindi greeting": (
        "नमस्ते, मैं Contoso से बात कर रहा हूँ। क्या आप मेरा शिपमेंट "
        "चेक कर सकते हैं?"
    ),
}


def _mock_analyze(text: str) -> dict:
    """Heuristic 'NLP' that's good enough for instructor demos."""
    t = text.lower()

    # Language detection — very dumb but works for the samples
    if re.search(r"[\u0900-\u097F]", text):
        language = ("Hindi", "hi", 0.99)
    elif re.search(r"[áéíóúñ¿¡]", t):
        language = ("Spanish", "es", 0.95)
    else:
        language = ("English", "en", 0.99)

    # Sentiment — keyword counting
    pos_words = ["thank", "great", "perfect", "happy", "love", "early",
                 "excellent", "definitely", "good"]
    neg_words = ["disappointed", "broken", "wait", "angry", "terrible",
                 "late", "no update", "still waiting", "not resolved"]
    pos = sum(t.count(w) for w in pos_words)
    neg = sum(t.count(w) for w in neg_words)
    total = max(pos + neg, 1)
    if pos > neg * 1.5:
        sentiment_label = "positive"
        sentiment_scores = {"positive": 0.85, "neutral": 0.10, "negative": 0.05}
    elif neg > pos * 1.5:
        sentiment_label = "negative"
        sentiment_scores = {"positive": 0.05, "neutral": 0.10, "negative": 0.85}
    else:
        sentiment_label = "mixed" if pos and neg else "neutral"
        sentiment_scores = {"positive": 0.40, "neutral": 0.40, "negative": 0.20}

    # Key phrases — naive noun-phrase-ish extraction
    candidates = re.findall(r"\b[A-Z][a-z]+(?:\s+[a-z]+){0,3}\b", text)
    key_phrases = list(dict.fromkeys(candidates))[:8]
    if not key_phrases:
        key_phrases = [w for w in text.split() if len(w) > 5][:8]

    # Entities — pattern matching
    entities = []
    for m in re.finditer(r"\bCON-\d+\b", text):
        entities.append({"text": m.group(), "category": "Product",
                         "subcategory": "ShipmentID", "confidence": 0.96})
    for name in ["Priya Sharma", "Rohan", "Mumbai", "Pune", "Hamburg",
                 "Contoso Logistics", "Contoso", "FedEx"]:
        if name in text:
            cat = "Person" if name in ("Priya Sharma", "Rohan") else (
                "Location" if name in ("Mumbai", "Pune", "Hamburg") else "Organization"
            )
            entities.append({"text": name, "category": cat,
                             "subcategory": "", "confidence": 0.93})
    for m in re.finditer(r"\b\d{1,2}(st|nd|rd|th)?\s+\w+\b", text):
        if any(month in m.group().lower() for month in
               ["jan", "feb", "mar", "apr", "may", "jun",
                "jul", "aug", "sep", "oct", "nov", "dec"]):
            entities.append({"text": m.group(), "category": "DateTime",
                             "subcategory": "Date", "confidence": 0.91})
    for m in re.finditer(r"\b(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\b",
                         text):
        entities.append({"text": m.group(), "category": "DateTime",
                         "subcategory": "DayOfWeek", "confidence": 0.97})

    # Token estimate — ~4 chars per token rule of thumb
    token_estimate = max(len(text) // 4, 1)

    return {
        "language": language,
        "sentiment_label": sentiment_label,
        "sentiment_scores": sentiment_scores,
        "key_phrases": key_phrases,
        "entities": entities,
        "tokens_estimate": token_estimate,
    }


# ─── Live calls — Azure AI Language ──────────────────────────────────────
def _live_analyze(text: str) -> dict:
    from azure.ai.textanalytics import TextAnalyticsClient
    from azure.core.credentials import AzureKeyCredential

    cfg = language_config()
    client = TextAnalyticsClient(
        endpoint=cfg["endpoint"],
        credential=AzureKeyCredential(cfg["key"]),
    )
    docs = [text]
    lang = client.detect_language(documents=docs)[0]
    sentiment = client.analyze_sentiment(documents=docs)[0]
    kp = client.extract_key_phrases(documents=docs)[0]
    ent = client.recognize_entities(documents=docs)[0]

    return {
        "language": (lang.primary_language.name,
                     lang.primary_language.iso6391_name,
                     lang.primary_language.confidence_score),
        "sentiment_label": sentiment.sentiment,
        "sentiment_scores": {
            "positive": sentiment.confidence_scores.positive,
            "neutral":  sentiment.confidence_scores.neutral,
            "negative": sentiment.confidence_scores.negative,
        },
        "key_phrases": list(kp.key_phrases),
        "entities": [
            {"text": e.text, "category": e.category,
             "subcategory": e.subcategory or "",
             "confidence": e.confidence_score}
            for e in ent.entities
        ],
        "tokens_estimate": max(len(text) // 4, 1),
    }


# ─── UI ──────────────────────────────────────────────────────────────────
def render():
    live = is_language_live()
    sense_header("language", live)

    concept_box(
        "What you're about to see",
        "ARIA's Language sense runs four classic NLP tasks in one shot: "
        "<b>language detection</b> (what tongue is this?), "
        "<b>sentiment analysis</b> (how does the writer feel?), "
        "<b>key phrase extraction</b> (what's it about?), and "
        "<b>named entity recognition</b> (who, where, when, what). "
        "These are the bread and butter of Azure AI Language.",
    )

    st.markdown("##### Pick a text to analyze")
    sample = st.selectbox("Sample", list(_MOCK_SAMPLES.keys()) + ["✏️ Custom"])
    if sample == "✏️ Custom":
        text = st.text_area("Your text", height=140,
                            placeholder="Paste a customer email or message...")
    else:
        text = st.text_area("Your text", value=_MOCK_SAMPLES[sample], height=140)

    if st.button("💬 Analyze with ARIA's Language sense", type="primary",
                 disabled=not text.strip()):
        with st.spinner("ARIA is reading between the lines..."):
            if live:
                try:
                    result = _live_analyze(text)
                except Exception as e:
                    st.error(f"Azure AI Language call failed: {e}")
                    result = _mock_analyze(text)
            else:
                time.sleep(0.8)
                result = _mock_analyze(text)

        # ── Top-line metrics ──
        c1, c2, c3 = st.columns(3)
        lang_name, lang_code, lang_conf = result["language"]
        c1.metric("Language", f"{lang_name} ({lang_code})", f"{lang_conf:.0%}")
        sent_emoji = {"positive": "😊", "negative": "😠",
                      "neutral": "😐", "mixed": "🤔"}.get(
            result["sentiment_label"], "🤔")
        c2.metric("Sentiment",
                  f"{sent_emoji} {result['sentiment_label'].title()}")
        c3.metric("≈ Tokens", result["tokens_estimate"])

        # ── Sentiment bars ──
        st.markdown("##### 🎚️ Sentiment confidence")
        for label, score in result["sentiment_scores"].items():
            st.progress(score, text=f"{label.title()} — {score:.0%}")

        # ── Key phrases ──
        st.markdown("##### 🔑 Key phrases")
        if result["key_phrases"]:
            chips = " ".join(
                f'<span style="background:#EFF6FC; color:#0078D4; '
                f'padding:4px 10px; border-radius:12px; margin:3px; '
                f'display:inline-block; font-size:0.9rem;">{p}</span>'
                for p in result["key_phrases"]
            )
            st.markdown(chips, unsafe_allow_html=True)
        else:
            st.caption("None found.")

        # ── Entities table ──
        st.markdown("##### 🏷️ Named entities")
        if result["entities"]:
            df = pd.DataFrame([{
                "Text": e["text"],
                "Category": e["category"],
                "Subcategory": e["subcategory"],
                "Confidence": f"{e['confidence']:.0%}",
            } for e in result["entities"]])
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.caption("No entities found.")

        st.caption(
            "💡 The Brain could now route this — e.g. an angry email "
            "mentioning a shipment ID triggers a priority callback."
        )

    # ── Tokenization mini-viz ──
    if text.strip():
        with st.expander("🔬 Bonus: see how the text gets tokenized"):
            st.write("A token ≈ 4 characters of English. Here's a rough "
                     "split (real BPE tokenization is smarter, but this "
                     "gives the right intuition):")
            tokens = re.findall(r"\w+|[^\w\s]", text)
            chips = " ".join(
                f'<span style="background:#F3F2F1; padding:3px 8px; '
                f'border-radius:6px; margin:2px; display:inline-block; '
                f'font-family:monospace; font-size:0.85rem;">{t}</span>'
                for t in tokens[:80]
            )
            st.markdown(chips, unsafe_allow_html=True)
            if len(tokens) > 80:
                st.caption(f"… and {len(tokens) - 80} more")

    # ── Code snippet ──
    with st.expander("📝 The code (Azure AI Language SDK)"):
        st.code(
            '''from azure.ai.textanalytics import TextAnalyticsClient
from azure.core.credentials import AzureKeyCredential
import os

client = TextAnalyticsClient(
    endpoint   = os.getenv("AZURE_LANGUAGE_ENDPOINT"),
    credential = AzureKeyCredential(os.getenv("AZURE_LANGUAGE_KEY")),
)

docs = ["I am extremely disappointed with shipment CON-4471."]

print("Language :", client.detect_language(docs)[0].primary_language.name)
print("Sentiment:", client.analyze_sentiment(docs)[0].sentiment)
print("Phrases  :", client.extract_key_phrases(docs)[0].key_phrases)

for ent in client.recognize_entities(docs)[0].entities:
    print(f"  {ent.text:25s} -> {ent.category}")
''',
            language="python",
        )

    concept_box(
        "AI-901 takeaway",
        "Expect questions on: <b>Azure AI Language</b> as the umbrella "
        "service for text NLP, the four core tasks "
        "(<b>language detection</b>, <b>sentiment</b>, "
        "<b>key phrase extraction</b>, <b>NER</b>), and the difference "
        "between <b>tokens</b> (model-level units) and <b>entities</b> "
        "(meaningful real-world things like people and places).",
    )
