"""
ARIA — Adaptive Reasoning & Intelligence Agent
═══════════════════════════════════════════════
Teaching demo for the AI-901 (Azure AI Fundamentals) exam.

ARIA is a fictional AI agent at Contoso Logistics with five senses:

    🧠 Brain    →  Generative AI       (Azure OpenAI / OpenAI / Groq)
    👁️ Eyes     →  Computer Vision     (Azure AI Vision)
    👂 Ears     →  Speech              (Azure AI Speech)
    📖 Reading  →  Document Intelligence (Azure AI Document Intelligence)
    💬 Language →  NLP                 (Azure AI Language)

…plus two cross-cutting tabs:

    ⚖️ Responsible AI  →  Microsoft's six principles, in practice
    💬 Talk to ARIA    →  the agent — ARIA orchestrates her senses

Run:
    pip install -r requirements.txt
    streamlit run app.py

Without any keys, every tab runs in DEMO mode (mocked responses).
Drop credentials into .env to upgrade pieces independently. The Brain
supports three LLM providers (Groq is free → easiest place to start).
"""
import streamlit as st

from utils.styles import inject_global_css, hero, SENSES, SUCCESS, WARNING
from utils.config import live_status_summary
from utils.llm import available_providers
from tabs import brain, eyes, ears, reading, language, responsible_ai, talk_to_aria


# ─── Page setup ──────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ARIA · Five Senses · AI-901",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)
inject_global_css()


# ─── Sidebar ─────────────────────────────────────────────────────────────
def render_sidebar() -> str:
    with st.sidebar:
        st.markdown("## 🤖 ARIA")
        st.caption("Adaptive Reasoning & Intelligence Agent")
        st.caption("Contoso Logistics · AI-901 Case Study")

        st.divider()
        st.markdown("##### Navigate")
        page = st.radio(
            "page",
            options=[
                "🏠 Home — meet ARIA",
                "🧠 Brain — Generative AI",
                "👁️ Eyes — Computer Vision",
                "👂 Ears — Speech",
                "📖 Reading — Document Intelligence",
                "💬 Language — NLP",
                "⚖️ Responsible AI",
                "💭 Talk to ARIA (agent)",
            ],
            label_visibility="collapsed",
        )

        st.divider()
        st.markdown("##### Sense status")
        st.caption(
            "Each sense runs LIVE when its `.env` keys are set, "
            "otherwise DEMO."
        )
        status = live_status_summary()
        for key, is_live in status.items():
            s = SENSES[key]
            badge = (
                f'<span style="color:{SUCCESS}; font-weight:600;">● LIVE</span>'
                if is_live else
                f'<span style="color:{WARNING}; font-weight:600;">◐ DEMO</span>'
            )
            st.markdown(
                f"{s['emoji']} **{s['name']}** &nbsp;·&nbsp; {badge}",
                unsafe_allow_html=True,
            )

        # Brain provider sub-panel
        providers = available_providers()
        if providers:
            st.caption("**Brain providers configured:**")
            for p in providers:
                st.markdown(
                    f'&nbsp;&nbsp;<span style="background:{p.badge_color}; '
                    f'color:white; padding:2px 8px; border-radius:8px; '
                    f'font-size:0.75rem;">{p.name}</span> '
                    f'<code style="font-size:0.75rem;">{p.model}</code>',
                    unsafe_allow_html=True,
                )
        else:
            st.caption(
                "💡 **Tip:** Get a free `GROQ_API_KEY` at "
                "[console.groq.com](https://console.groq.com) to "
                "upgrade Brain & Talk-to-ARIA to a real LLM in 60 seconds."
            )

        st.divider()
        with st.expander("ℹ️ About this demo"):
            st.markdown(
                "Teaching app for **AI-901 (Azure AI Fundamentals)**. "
                "Every tab follows the same template: concept → live "
                "demo → SDK code → exam tip. Demo mode works fully "
                "offline — perfect for the first class."
            )
        return page


# ─── Home ────────────────────────────────────────────────────────────────
def render_home():
    hero(
        "Meet ARIA — an AI with Five Senses",
        "A teaching case study for Microsoft AI-901 · Contoso Logistics",
    )

    st.markdown(
        """
        ARIA is the AI agent we're building for **Contoso Logistics**.
        Her job is to help operations track containers, read paperwork,
        answer customer calls, and reason about what to do next. To do
        that, she needs to **see, hear, read, understand language, and
        think** — just like a person.

        Each sense is powered by one Azure AI service. Open any tab in
        the sidebar to meet that sense. Or jump straight to **💭 Talk
        to ARIA** to see all five senses working together as an agent.
        """
    )

    st.markdown("##### The five senses, at a glance")
    sense_keys = list(SENSES.keys())
    cols = st.columns(3)
    for i, key in enumerate(sense_keys):
        s = SENSES[key]
        with cols[i % 3]:
            st.markdown(
                f"""
                <div class="sense-card" style="border-top: 4px solid {s['color']};">
                    <div class="sense-card-emoji">{s['emoji']}</div>
                    <div class="sense-card-title">{s['name']} — {s['subtitle']}</div>
                    <div class="sense-card-sub">{s['azure']}</div>
                    <div>{s['tagline']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # ── Two cross-cutting tabs ──
    st.markdown("##### Plus two cross-cutting lessons")
    cc1, cc2 = st.columns(2)
    with cc1:
        st.markdown(
            """
            <div class="sense-card" style="border-top: 4px solid #5C2D91;">
                <div class="sense-card-emoji">⚖️</div>
                <div class="sense-card-title">Responsible AI</div>
                <div class="sense-card-sub">Microsoft's 6 principles, in practice</div>
                <div>Each principle paired with a live ARIA failure and the
                fix. Ends with a scenario-mapping quiz in the exact shape
                AI-901 uses.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with cc2:
        st.markdown(
            """
            <div class="sense-card" style="border-top: 4px solid #D13438;">
                <div class="sense-card-emoji">💭</div>
                <div class="sense-card-title">Talk to ARIA (agent demo)</div>
                <div class="sense-card-sub">Chat · streaming · mic · tool calling</div>
                <div>Where ARIA stops being five demos and becomes one
                AI agent. Drop an image, paste an email, record audio —
                she picks which sense to use.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ── Storyline ──
    st.markdown("##### How the senses work together — a tiny story")
    st.markdown(
        """
        > A customer calls Contoso Logistics about a late shipment.
        > 
        > 1. **👂 Ears** transcribe the call → *"Where is shipment CON-4471?"*
        > 2. **💬 Language** detects frustration and extracts the shipment ID.
        > 3. **📖 Reading** opens the bill-of-lading PDF and extracts carrier, container ID, ETA.
        > 4. **👁️ Eyes** check the latest dock photo to confirm the cargo seal is intact.
        > 5. **🧠 Brain** stitches it all together and decides: call back the customer, escalate to cold-storage, or notify customs.
        > 
        > That last step is exactly what **💭 Talk to ARIA** demonstrates — try it.
        """
    )

    # ── Exam alignment ──
    st.markdown("##### How this maps to the AI-901 exam")
    st.markdown(
        """
        | AI-901 workload | ARIA's piece | Azure service |
        |---|---|---|
        | Generative AI **and agents** | 🧠 Brain + 💭 Talk to ARIA | **Azure OpenAI** / Microsoft Foundry |
        | Computer Vision | 👁️ Eyes | **Azure AI Vision** |
        | Speech | 👂 Ears | **Azure AI Speech** |
        | Document Intelligence | 📖 Reading | **Azure AI Document Intelligence** |
        | Natural Language Processing | 💬 Language | **Azure AI Language** |
        | Responsible AI principles | ⚖️ Responsible AI | (all of the above) |
        """
    )

    st.info(
        "👉 Open any sense from the sidebar to see the live demo, the "
        "Python SDK code, and the AI-901 exam takeaway."
    )


# ─── Router ──────────────────────────────────────────────────────────────
def main():
    page = render_sidebar()
    if page.startswith("🏠"):
        render_home()
    elif page.startswith("🧠"):
        brain.render()
    elif page.startswith("👁️"):
        eyes.render()
    elif page.startswith("👂"):
        ears.render()
    elif page.startswith("📖"):
        reading.render()
    elif page.startswith("💬"):
        language.render()
    elif page.startswith("⚖️"):
        responsible_ai.render()
    elif page.startswith("💭"):
        talk_to_aria.render()


if __name__ == "__main__":
    main()
