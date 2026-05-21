"""
ARIA — Shared styles and UI helpers.

Microsoft Learn-inspired palette + small helper functions used across all
five sense tabs. Keeping everything visual in one place makes it easy for
instructors to rebrand or tweak colors during class.
"""
import streamlit as st


# ─── Palette (Microsoft-ish) ─────────────────────────────────────────────
PRIMARY = "#0078D4"      # MS Azure blue
ACCENT = "#5C2D91"       # MS purple
SUCCESS = "#107C10"      # MS green
WARNING = "#FFB900"      # MS amber
DANGER = "#D13438"       # MS red
INK = "#1B1B1B"
SUBTLE = "#605E5C"
SURFACE = "#FAF9F8"


# ─── Sense metadata — single source of truth ─────────────────────────────
SENSES = {
    "brain": {
        "emoji": "🧠",
        "name": "Brain",
        "subtitle": "Generative AI",
        "azure": "Azure OpenAI / Microsoft Foundry",
        "color": ACCENT,
        "tagline": "How ARIA reasons, plans, and produces language.",
    },
    "eyes": {
        "emoji": "👁️",
        "name": "Eyes",
        "subtitle": "Computer Vision",
        "azure": "Azure AI Vision",
        "color": PRIMARY,
        "tagline": "How ARIA sees the world in images and video.",
    },
    "ears": {
        "emoji": "👂",
        "name": "Ears",
        "subtitle": "Speech",
        "azure": "Azure AI Speech",
        "color": SUCCESS,
        "tagline": "How ARIA listens to people and speaks back.",
    },
    "reading": {
        "emoji": "📖",
        "name": "Reading",
        "subtitle": "Document Intelligence",
        "azure": "Azure AI Document Intelligence",
        "color": WARNING,
        "tagline": "How ARIA reads forms, invoices, and structured docs.",
    },
    "language": {
        "emoji": "💬",
        "name": "Language",
        "subtitle": "Natural Language Processing",
        "azure": "Azure AI Language",
        "color": DANGER,
        "tagline": "How ARIA understands meaning in human text.",
    },
}


def inject_global_css():
    """Microsoft Learn-style typography + spacing tweaks."""
    st.markdown(
        f"""
        <style>
        /* Microsoft-style font stack */
        html, body, [class*="css"] {{
            font-family: "Segoe UI", -apple-system, BlinkMacSystemFont,
                         "Helvetica Neue", Arial, sans-serif;
        }}

        /* Tighter top padding so the hero sits up nicely */
        .block-container {{
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1100px;
        }}

        /* Hero card */
        .aria-hero {{
            background: linear-gradient(135deg, {PRIMARY} 0%, {ACCENT} 100%);
            color: white;
            padding: 28px 32px;
            border-radius: 12px;
            margin-bottom: 20px;
        }}
        .aria-hero h1 {{
            color: white;
            margin: 0 0 6px 0;
            font-size: 2rem;
            font-weight: 600;
        }}
        .aria-hero p {{
            color: rgba(255,255,255,0.92);
            margin: 0;
            font-size: 1.05rem;
        }}

        /* Sense card on home page */
        .sense-card {{
            border: 1px solid #E1DFDD;
            border-radius: 10px;
            padding: 18px 20px;
            margin-bottom: 12px;
            background: {SURFACE};
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }}
        .sense-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(0,0,0,0.08);
        }}
        .sense-card-emoji {{ font-size: 2rem; line-height: 1; }}
        .sense-card-title {{
            font-weight: 600;
            font-size: 1.1rem;
            color: {INK};
            margin: 6px 0 2px 0;
        }}
        .sense-card-sub {{
            color: {SUBTLE};
            font-size: 0.9rem;
            margin-bottom: 8px;
        }}

        /* Concept callout — used on every tab to teach an AI-901 concept */
        .concept-box {{
            background: #F3F2F1;
            border-left: 4px solid {PRIMARY};
            padding: 14px 16px;
            border-radius: 4px;
            margin: 12px 0;
        }}
        .concept-box-title {{
            font-weight: 600;
            color: {INK};
            margin-bottom: 4px;
            font-size: 0.95rem;
        }}

        /* Mode pill (Demo vs Live) */
        .mode-pill {{
            display: inline-block;
            padding: 3px 10px;
            border-radius: 12px;
            font-size: 0.78rem;
            font-weight: 600;
            margin-left: 8px;
            vertical-align: middle;
        }}
        .mode-pill.demo {{ background: {WARNING}; color: #3B2C00; }}
        .mode-pill.live {{ background: {SUCCESS}; color: white; }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def hero(title: str, subtitle: str):
    """Render the gradient hero block at the top of a page."""
    st.markdown(
        f"""
        <div class="aria-hero">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def concept_box(title: str, body: str):
    """A teaching callout — quick explanation of an AI-901 concept."""
    st.markdown(
        f"""
        <div class="concept-box">
            <div class="concept-box-title">💡 {title}</div>
            <div>{body}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def mode_pill(is_live: bool):
    """Show whether this sense is running on real Azure or mock data."""
    if is_live:
        return '<span class="mode-pill live">● LIVE on Azure</span>'
    return '<span class="mode-pill demo">◐ DEMO MODE</span>'


def sense_header(sense_key: str, is_live: bool):
    """Standard header used at the top of every sense tab."""
    s = SENSES[sense_key]
    st.markdown(
        f"""
        <h2 style="margin-bottom:4px;">
            {s['emoji']} {s['name']} — {s['subtitle']}
            {mode_pill(is_live)}
        </h2>
        <p style="color:{SUBTLE}; margin-top:0;">
            Powered by <b>{s['azure']}</b> · {s['tagline']}
        </p>
        """,
        unsafe_allow_html=True,
    )
