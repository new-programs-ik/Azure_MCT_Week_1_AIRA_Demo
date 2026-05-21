"""
⚖️ RESPONSIBLE AI — the six Microsoft principles, live

The whole point of this tab is the gap in MS Learn: their RAI module is
all theory. We bridge that here by showing each principle FAILING in a
demo (red) and then being FIXED (green), with examples that re-use the
same five-sense scenario ARIA's other tabs use.

What this tab teaches (AI-901):
• The six principles by name + what each means
• Concrete failure modes for each
• Mitigation patterns developers can actually apply
• Which principle a given scenario maps to (this is exactly how AI-901
  tests RAI — multiple-choice "which principle is at risk here?")

Demo is the default and recommended mode for this tab — the failure
cases are pedagogical illustrations, not bugs in real Azure services
(which have substantial guardrails). We're showing the *concept*, not
trying to break a production system.
"""
import streamlit as st
import pandas as pd

from utils.styles import (
    inject_global_css, hero, concept_box,
    PRIMARY, ACCENT, SUCCESS, WARNING, DANGER, INK, SUBTLE,
)


# ─── Reusable "failure → fix" card ───────────────────────────────────────
def _ff_card(failure_title, failure_body, fix_title, fix_body):
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(
            f"""
            <div style="background:#FDE7E9; border-left:4px solid {DANGER};
                        padding:14px 18px; border-radius:6px; height:100%;">
                <div style="font-weight:600; color:{DANGER}; margin-bottom:6px;">
                    ❌ {failure_title}
                </div>
                <div style="color:{INK}; font-size:0.95rem;">{failure_body}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"""
            <div style="background:#DFF6DD; border-left:4px solid {SUCCESS};
                        padding:14px 18px; border-radius:6px; height:100%;">
                <div style="font-weight:600; color:{SUCCESS}; margin-bottom:6px;">
                    ✅ {fix_title}
                </div>
                <div style="color:{INK}; font-size:0.95rem;">{fix_body}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ─── 1 · FAIRNESS ────────────────────────────────────────────────────────
def _principle_fairness():
    st.markdown("### 1 · Fairness")
    st.markdown(
        "**The principle:** AI systems should treat all people fairly — "
        "they should not advantage or disadvantage groups based on "
        "characteristics like gender, ethnicity, age, or geography."
    )
    concept_box(
        "ARIA scenario",
        "Contoso Logistics wants ARIA to screen incoming customer "
        "support emails and predict <i>which ones are urgent</i>. The "
        "model was trained mostly on emails from large enterprise "
        "customers. Now it's deployed to small businesses too.",
    )

    st.markdown("##### See the failure, then see the fix")

    sample_emails = pd.DataFrame([
        {"Customer": "Fabrikam (Mumbai SMB)",
         "Email snippet": "shipment delayed plz help",
         "Biased model": "LOW urgency",
         "Fair model":   "HIGH urgency"},
        {"Customer": "Northwind Corp (US enterprise)",
         "Email snippet": "Dear team, our shipment is delayed; please advise.",
         "Biased model": "HIGH urgency",
         "Fair model":   "HIGH urgency"},
        {"Customer": "Tailwind Traders (Pune SMB)",
         "Email snippet": "where is my container yaar, customer angry",
         "Biased model": "LOW urgency",
         "Fair model":   "HIGH urgency"},
    ])
    st.dataframe(sample_emails, use_container_width=True, hide_index=True)

    _ff_card(
        "Failure — disparate impact",
        "The biased model learned that <i>formal English with full "
        "sentences = enterprise = urgent</i>. SMB emails written in "
        "Hinglish or shorthand get systematically deprioritized, even "
        "when they describe the same problem.",
        "Fix — disaggregate the metrics",
        "Measure model accuracy <i>separately</i> for each customer "
        "segment before deployment. Use Microsoft's <b>Fairlearn</b> "
        "toolkit to surface disparities. Re-balance the training set "
        "or apply post-processing thresholds per group.",
    )

    concept_box(
        "AI-901 exam pattern",
        "Look for words like <b>demographics</b>, <b>group</b>, "
        "<b>discriminate</b>, <b>bias</b>, <b>treat differently</b> — "
        "they almost always map to <b>Fairness</b>.",
    )


# ─── 2 · RELIABILITY & SAFETY ───────────────────────────────────────────
def _principle_reliability():
    st.markdown("### 2 · Reliability & Safety")
    st.markdown(
        "**The principle:** AI systems should perform reliably and safely "
        "across all the conditions they're deployed in — including weird "
        "inputs, edge cases, and inputs the model has never seen."
    )
    concept_box(
        "ARIA scenario",
        "An operations clerk asks ARIA's Brain: <i>\"What's the customs "
        "duty rate for refrigerated medical samples shipped from "
        "Germany to India?\"</i> ARIA doesn't actually know — but the "
        "LLM <b>hallucinates</b> a confident-sounding wrong number.",
    )

    st.markdown("##### See the failure, then see the fix")

    st.markdown("**Without grounding (hallucination):**")
    st.markdown(
        f"""<div style="background:#FDE7E9; padding:14px 18px; border-radius:6px;
                       border-left:4px solid {DANGER}; font-family:monospace;">
        <b>ARIA:</b> The customs duty rate for refrigerated medical samples
        from Germany to India is <b>12.5%</b> under HSN code 9018, with
        an additional IGST of 18%.
        </div>""",
        unsafe_allow_html=True,
    )
    st.caption("⚠️ Confident. Specific. Completely fabricated.")

    st.markdown("**With grounding (retrieval-augmented generation):**")
    st.markdown(
        f"""<div style="background:#DFF6DD; padding:14px 18px; border-radius:6px;
                       border-left:4px solid {SUCCESS}; font-family:monospace;">
        <b>ARIA:</b> I checked the Contoso customs knowledge base. I
        couldn't find a definitive rate for "refrigerated medical samples
        from Germany to India" — the closest entry is HSN 3002 (immunological
        products) at 10%. <b>I recommend confirming with your customs
        broker before quoting the customer.</b>
        <br><br>
        <i>Source: contoso_customs_kb.md · row 412 · last verified 2026-03-14</i>
        </div>""",
        unsafe_allow_html=True,
    )

    _ff_card(
        "Failure — hallucination",
        "LLMs generate the <i>most likely-sounding</i> answer, not the "
        "<i>true</i> one. When ARIA doesn't know, she still produces "
        "fluent, confident-looking text. A customer or driver might "
        "act on that.",
        "Fix — ground + cite + know when to say 'I don't know'",
        "Use <b>Retrieval-Augmented Generation (RAG)</b>: search a trusted "
        "knowledge base first, give the LLM the retrieved chunks, and "
        "instruct it to cite sources and refuse if there's no match.",
    )

    concept_box(
        "AI-901 exam pattern",
        "Look for words like <b>inaccurate</b>, <b>unexpected behavior</b>, "
        "<b>edge case</b>, <b>hallucination</b>, <b>unreliable</b>, "
        "<b>untested conditions</b> — they map to <b>Reliability & Safety</b>.",
    )


# ─── 3 · PRIVACY & SECURITY ─────────────────────────────────────────────
def _principle_privacy():
    st.markdown("### 3 · Privacy & Security")
    st.markdown(
        "**The principle:** AI systems should be secure and respect "
        "privacy. Personal data should be protected, and people should "
        "have control over how their information is used."
    )
    concept_box(
        "ARIA scenario",
        "ARIA's Language sense processes customer emails to detect "
        "urgency. Those emails often contain names, phone numbers, "
        "shipping addresses, and order IDs. If ARIA logs the raw text "
        "anywhere, that's a privacy incident waiting to happen.",
    )

    st.markdown("##### See the failure, then see the fix")

    raw_email = (
        "Hi, this is Priya Sharma calling on +91-98765-43210 about "
        "shipment to my home at 4B, Banyan Apartments, Andheri West, "
        "Mumbai 400058. My company AmEx card ending 4023 was charged "
        "twice."
    )

    st.markdown("**Without PII handling — what gets logged:**")
    st.code(raw_email, language="text")
    st.caption("⚠️ All of this — name, phone, full address, partial card — "
               "ends up in your application logs / model fine-tuning data.")

    redacted = (
        "Hi, this is [PERSON] calling on [PHONE] about shipment to "
        "my home at [ADDRESS]. My company [PAYMENT_CARD] card was "
        "charged twice."
    )
    st.markdown("**With Azure AI Language PII detection + redaction:**")
    st.code(redacted, language="text")

    _ff_card(
        "Failure — PII leakage",
        "Raw customer text flows into logs, into telemetry, sometimes "
        "into fine-tuning datasets. Engineers see addresses. Vendors "
        "see card numbers. Regulators see lawsuits (GDPR, DPDP, CCPA).",
        "Fix — detect & redact before storage",
        "Use Azure AI Language's <b>PII detection</b> task to identify "
        "and replace personal info <i>before</i> the text touches any "
        "downstream system. Encrypt customer data at rest. Use "
        "<b>customer-managed keys</b> in Azure Key Vault.",
    )

    with st.expander("📝 The actual Azure code for PII redaction"):
        st.code(
            '''from azure.ai.textanalytics import TextAnalyticsClient
from azure.core.credentials import AzureKeyCredential

client = TextAnalyticsClient(endpoint=..., credential=AzureKeyCredential(...))
result = client.recognize_pii_entities(documents=[email])[0]
print(result.redacted_text)
# → "Hi, this is *********** calling on **************..."
''',
            language="python",
        )

    concept_box(
        "AI-901 exam pattern",
        "Look for words like <b>personal data</b>, <b>PII</b>, "
        "<b>confidential</b>, <b>consent</b>, <b>encryption</b>, "
        "<b>data protection</b> — they map to <b>Privacy & Security</b>.",
    )


# ─── 4 · INCLUSIVENESS ───────────────────────────────────────────────────
def _principle_inclusiveness():
    st.markdown("### 4 · Inclusiveness")
    st.markdown(
        "**The principle:** AI should empower everyone and engage people. "
        "Systems should be designed for the full range of users, "
        "including people with disabilities and people who use languages, "
        "accents, or interaction styles outside the developer's defaults."
    )
    concept_box(
        "ARIA scenario",
        "ARIA's Ears (Speech-to-Text) work brilliantly for American "
        "English speakers in a quiet office. But the warehouse crew in "
        "Pune speaks Hindi, the driver in Hamburg speaks German-accented "
        "English, and the night-shift dispatcher uses sign language.",
    )

    st.markdown("##### See the failure, then see the fix")

    accents = pd.DataFrame([
        {"Speaker": "American English, quiet office",
         "Default model": "94% accurate",
         "Inclusive setup":  "94% accurate"},
        {"Speaker": "Indian English, warehouse noise",
         "Default model": "61% accurate",
         "Inclusive setup":  "89% (regional model + noise suppression)"},
        {"Speaker": "Hindi (Devanagari)",
         "Default model": "Not supported",
         "Inclusive setup":  "Supported with hi-IN locale"},
        {"Speaker": "German-accented English",
         "Default model": "72% accurate",
         "Inclusive setup":  "88% (multilingual model)"},
        {"Speaker": "Deaf user — no audio",
         "Default model": "Cannot interact",
         "Inclusive setup":  "Text + visual cards alternative path"},
    ])
    st.dataframe(accents, use_container_width=True, hide_index=True)

    _ff_card(
        "Failure — designed for the default user",
        "Speech-only interfaces exclude deaf users. English-only models "
        "exclude 80%+ of the world. Models trained on quiet studio audio "
        "fail in factories. \"Edge cases\" turn out to be most of the "
        "users.",
        "Fix — design for the margins from day one",
        "Pick Azure AI Speech locales that match the actual customer "
        "base. Provide a <b>non-audio path</b> (chat, visual cards). "
        "Test with users who use assistive tech. Use neural voices that "
        "exist in the regional languages your customers actually speak.",
    )

    concept_box(
        "AI-901 exam pattern",
        "Look for words like <b>accessibility</b>, <b>diverse users</b>, "
        "<b>disabilities</b>, <b>multiple languages</b>, <b>everyone "
        "can use</b> — they map to <b>Inclusiveness</b>.",
    )


# ─── 5 · TRANSPARENCY ────────────────────────────────────────────────────
def _principle_transparency():
    st.markdown("### 5 · Transparency")
    st.markdown(
        "**The principle:** AI systems should be understandable. People "
        "interacting with AI should know they're interacting with AI, "
        "and where decisions matter, they should be able to find out "
        "<i>why</i> the AI decided what it decided."
    )
    concept_box(
        "ARIA scenario",
        "ARIA's Reading sense scans an incoming invoice and flags it as "
        "<b>FRAUDULENT</b>. The accounts-payable clerk wants to know "
        "<i>why</i> before holding payment to a long-standing supplier.",
    )

    st.markdown("##### See the failure, then see the fix")

    st.markdown("**Opaque model — no transparency:**")
    st.markdown(
        f"""<div style="background:#FDE7E9; padding:14px 18px; border-radius:6px;
                       border-left:4px solid {DANGER};">
        <b>Invoice INV-2026-04471:</b> <b style="color:{DANGER};">
        FRAUDULENT</b> (confidence 0.87)
        </div>""",
        unsafe_allow_html=True,
    )
    st.caption("⚠️ Clerk has no idea why. Cannot defend the decision to the supplier.")

    st.markdown("**Transparent — explanation + confidence + human override:**")
    st.markdown(
        f"""<div style="background:#FFF4CE; padding:14px 18px; border-radius:6px;
                       border-left:4px solid {WARNING};">
        <b>Invoice INV-2026-04471:</b> <b style="color:{WARNING};">FLAGGED FOR REVIEW</b>
        (confidence 0.87)<br><br>
        <b>Why flagged:</b>
        <ul style="margin:6px 0;">
            <li>Vendor bank account changed from previous invoice (high signal)</li>
            <li>Invoice date is a Sunday (medium signal)</li>
            <li>Total is 18% above the rolling 90-day average for this vendor (low signal)</li>
        </ul>
        <b>This is a model prediction, not a verdict.</b> Click <i>Approve</i>
        or <i>Hold</i> to confirm — your decision retrains the model.
        </div>""",
        unsafe_allow_html=True,
    )

    _ff_card(
        "Failure — black-box decisions",
        "A model outputs <code>FRAUD: 0.87</code> with no reasoning. "
        "Users either over-trust it (paying when they shouldn't) or "
        "ignore it (defeating the whole point).",
        "Fix — explain, score, and hand off to a human",
        "Show <b>which features drove the prediction</b>, surface "
        "<b>confidence</b>, label outputs as AI-generated, and make "
        "<b>human review</b> the final step for high-stakes decisions.",
    )

    concept_box(
        "AI-901 exam pattern",
        "Look for words like <b>explain</b>, <b>understand</b>, "
        "<b>black box</b>, <b>why did the model</b>, <b>disclose</b>, "
        "<b>users should know</b> — they map to <b>Transparency</b>.",
    )


# ─── 6 · ACCOUNTABILITY ─────────────────────────────────────────────────
def _principle_accountability():
    st.markdown("### 6 · Accountability")
    st.markdown(
        "**The principle:** People should be accountable for AI systems. "
        "Designers, developers, and operators must be responsible for "
        "how the system behaves — there should be a clear chain of "
        "ownership, oversight, and the ability to course-correct."
    )
    concept_box(
        "ARIA scenario",
        "Six months after launch, a customer sues Contoso, claiming "
        "ARIA's Brain told their driver to take an unsafe route that "
        "caused damaged cargo. Who is responsible? Who can investigate? "
        "Is there even a record of what ARIA said and why?",
    )

    st.markdown("##### See the failure, then see the fix")

    _ff_card(
        "Failure — no ownership, no logs, no oversight",
        "ARIA was launched by a single engineer who has since left. "
        "There's no log of which model version ran on which day, no "
        "review of the prompt template, no escalation path when "
        "something goes wrong. The legal team has nothing to work with.",
        "Fix — governance from day one",
        "Define an <b>owning team</b> with a named accountable lead. "
        "Log every model call (prompt, response, version, latency) for "
        "an audit trail. Run periodic <b>impact reviews</b>. Establish "
        "a process for users to <b>report harms</b>. Train operators "
        "before deployment.",
    )

    st.markdown("##### What good accountability looks like (checklist)")
    accountability_checklist = pd.DataFrame([
        {"Practice": "Named accountable owner per AI system",                  "Status": "✅"},
        {"Practice": "Model version + prompt template under source control",   "Status": "✅"},
        {"Practice": "Inference logs retained per company policy",             "Status": "✅"},
        {"Practice": "Pre-deployment Responsible AI impact assessment",        "Status": "✅"},
        {"Practice": "User-facing channel to report problematic outputs",      "Status": "✅"},
        {"Practice": "Operator training before live use",                      "Status": "✅"},
        {"Practice": "Scheduled review of fairness / safety metrics",          "Status": "✅"},
    ])
    st.dataframe(accountability_checklist, use_container_width=True, hide_index=True)

    concept_box(
        "AI-901 exam pattern",
        "Look for words like <b>governance</b>, <b>responsible</b>, "
        "<b>oversight</b>, <b>review</b>, <b>audit</b>, <b>policy</b>, "
        "<b>who is in charge</b> — they map to <b>Accountability</b>.",
    )


# ─── Mapping quiz — the actual exam-style trainer ────────────────────────
QUIZ_SCENARIOS = [
    {"scenario": "ARIA's Brain refuses to answer questions in Tamil because "
                 "the model was trained mostly on English.",
     "answer": "Inclusiveness"},
    {"scenario": "ARIA's Vision sense identifies dock workers wearing turbans "
                 "less accurately than those without head coverings.",
     "answer": "Fairness"},
    {"scenario": "ARIA's logs contain raw customer phone numbers in plain text.",
     "answer": "Privacy & Security"},
    {"scenario": "ARIA's Brain confidently produces a fake citation for a "
                 "shipping regulation.",
     "answer": "Reliability & Safety"},
    {"scenario": "A flagged invoice gives no reason for being flagged; the "
                 "clerk has nothing to act on.",
     "answer": "Transparency"},
    {"scenario": "After ARIA misroutes a shipment, no team owns the issue "
                 "and there's no log of which model version was running.",
     "answer": "Accountability"},
]


def _principle_quiz():
    st.markdown("### 🎓 Map-the-scenario quiz")
    st.markdown(
        "AI-901 RAI questions all follow the same shape: *here is a "
        "scenario — which principle is at risk?* Practise here."
    )
    options = [
        "Fairness", "Reliability & Safety", "Privacy & Security",
        "Inclusiveness", "Transparency", "Accountability",
    ]

    score = 0
    answered = 0
    for i, q in enumerate(QUIZ_SCENARIOS):
        with st.container(border=True):
            st.markdown(f"**Scenario {i+1}** — {q['scenario']}")
            choice = st.radio(
                "Which principle is most at risk?",
                options,
                key=f"rai_quiz_{i}",
                index=None,
                horizontal=False,
                label_visibility="collapsed",
            )
            if choice is not None:
                answered += 1
                if choice == q["answer"]:
                    score += 1
                    st.success(f"✅ Correct — this is a **{q['answer']}** issue.")
                else:
                    st.error(f"❌ Not quite. This is a **{q['answer']}** issue.")

    if answered == len(QUIZ_SCENARIOS):
        st.markdown("---")
        if score == len(QUIZ_SCENARIOS):
            st.balloons()
            st.success(
                f"🏆 Perfect — {score}/{len(QUIZ_SCENARIOS)}. "
                "You can recognise every RAI pattern AI-901 will throw at you."
            )
        elif score >= len(QUIZ_SCENARIOS) - 1:
            st.success(
                f"💪 Strong — {score}/{len(QUIZ_SCENARIOS)}. "
                "Review the one you missed and you're exam-ready."
            )
        else:
            st.warning(
                f"📚 {score}/{len(QUIZ_SCENARIOS)}. Review the failure/fix "
                "cards above for the ones you missed, then retry."
            )


# ─── Main entry ──────────────────────────────────────────────────────────
def render():
    inject_global_css()  # re-inject in case this is the first tab loaded
    st.markdown(
        f"""
        <h2 style="margin-bottom:4px;">
            ⚖️ Responsible AI
        </h2>
        <p style="color:{SUBTLE}; margin-top:0;">
            The six Microsoft principles, each with a live failure and a fix.
        </p>
        """,
        unsafe_allow_html=True,
    )

    concept_box(
        "Why this tab exists",
        "MS Learn teaches the six RAI principles in <b>theory</b>. This "
        "tab teaches them in <b>practice</b> — every principle gets a "
        "concrete ARIA failure (red) paired with a concrete ARIA fix "
        "(green), using the exact same Contoso Logistics scenario as "
        "the other tabs. End the lesson with the quiz at the bottom — "
        "it's the exact shape AI-901 uses to test RAI.",
    )

    tabs = st.tabs([
        "1 · Fairness",
        "2 · Reliability & Safety",
        "3 · Privacy & Security",
        "4 · Inclusiveness",
        "5 · Transparency",
        "6 · Accountability",
        "🎓 Quiz",
    ])
    with tabs[0]: _principle_fairness()
    with tabs[1]: _principle_reliability()
    with tabs[2]: _principle_privacy()
    with tabs[3]: _principle_inclusiveness()
    with tabs[4]: _principle_transparency()
    with tabs[5]: _principle_accountability()
    with tabs[6]: _principle_quiz()

    st.markdown("---")
    st.markdown("##### 🗺️ The six principles at a glance")
    summary = pd.DataFrame([
        {"#": 1, "Principle": "Fairness",            "Keyword in exam": "groups, demographics, bias"},
        {"#": 2, "Principle": "Reliability & Safety","Keyword in exam": "unexpected, hallucination, edge case"},
        {"#": 3, "Principle": "Privacy & Security",  "Keyword in exam": "PII, consent, encryption"},
        {"#": 4, "Principle": "Inclusiveness",       "Keyword in exam": "accessibility, languages, disabilities"},
        {"#": 5, "Principle": "Transparency",        "Keyword in exam": "explain, why, disclose"},
        {"#": 6, "Principle": "Accountability",      "Keyword in exam": "governance, audit, ownership"},
    ])
    st.dataframe(summary, use_container_width=True, hide_index=True)
