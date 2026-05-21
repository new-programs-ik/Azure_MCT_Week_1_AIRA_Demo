"""
📖 READING — Document Intelligence (Azure AI Document Intelligence)

What this tab teaches (AI-901 alignment):
─────────────────────────────────────────
• What information extraction means
• OCR vs structured form/field extraction
• Prebuilt models (invoice, receipt, ID, business card) vs custom models
• Why "reading" is a different problem from generic OCR

In ARIA's body, the Reading sense handles paperwork — bills of lading,
invoices, customs declarations, IDs. It pulls out the *fields*, not just
the text.
"""
import time
import streamlit as st
import pandas as pd

from utils.styles import sense_header, concept_box, WARNING
from utils.config import reading_config, is_reading_live


# ─── Mock invoice — what a learner sees in demo mode ─────────────────────
_MOCK_INVOICE = {
    "doc_type": "invoice",
    "raw_text_preview": (
        "CONTOSO LOGISTICS\n"
        "Invoice #: INV-2026-04471\n"
        "Date: 03-May-2026\n"
        "Bill to: Fabrikam Imports Pvt Ltd, Mumbai\n"
        "──────────────────────────────────────\n"
        "Container handling   CON-4471   1   ₹12,400\n"
        "Cold-storage fee     7 days     7    ₹3,500\n"
        "Customs broker fee              1    ₹4,800\n"
        "──────────────────────────────────────\n"
        "Subtotal:                          ₹20,700\n"
        "GST (18%):                          ₹3,726\n"
        "TOTAL:                             ₹24,426\n"
        "Due: 17-May-2026"
    ),
    "fields": {
        "VendorName": ("Contoso Logistics", 0.99),
        "CustomerName": ("Fabrikam Imports Pvt Ltd", 0.98),
        "InvoiceId": ("INV-2026-04471", 0.99),
        "InvoiceDate": ("2026-05-03", 0.97),
        "DueDate": ("2026-05-17", 0.96),
        "InvoiceTotal": ("₹24,426", 0.99),
        "SubTotal": ("₹20,700", 0.98),
        "TotalTax": ("₹3,726", 0.97),
    },
    "line_items": [
        {"Description": "Container handling — CON-4471", "Qty": 1, "Amount": "₹12,400"},
        {"Description": "Cold-storage fee",              "Qty": 7, "Amount": "₹3,500"},
        {"Description": "Customs broker fee",            "Qty": 1, "Amount": "₹4,800"},
    ],
}

_MOCK_RECEIPT = {
    "doc_type": "receipt",
    "raw_text_preview": (
        "FUEL & DIESEL STATION\n"
        "Mumbai-Pune Expressway, Khalapur\n"
        "──────────────────────────────\n"
        "Date: 04-May-2026  18:42\n"
        "Diesel — 42.50 L      ₹4,335.00\n"
        "──────────────────────────────\n"
        "Total:                ₹4,335.00\n"
        "Paid: UPI · Vehicle MH-04-AB-2341"
    ),
    "fields": {
        "MerchantName": ("Fuel & Diesel Station", 0.95),
        "TransactionDate": ("2026-05-04", 0.98),
        "TransactionTime": ("18:42", 0.96),
        "Total": ("₹4,335.00", 0.99),
        "PaymentMethod": ("UPI", 0.92),
    },
    "line_items": [
        {"Description": "Diesel — 42.50 L", "Qty": 1, "Amount": "₹4,335.00"},
    ],
}


# ─── Live call ───────────────────────────────────────────────────────────
def _live_extract(file_bytes: bytes, model_id: str) -> dict:
    """Call Document Intelligence with a prebuilt model id."""
    from azure.ai.documentintelligence import DocumentIntelligenceClient
    from azure.ai.documentintelligence.models import AnalyzeDocumentRequest
    from azure.core.credentials import AzureKeyCredential

    cfg = reading_config()
    client = DocumentIntelligenceClient(
        endpoint=cfg["endpoint"],
        credential=AzureKeyCredential(cfg["key"]),
    )
    poller = client.begin_analyze_document(
        model_id=model_id,
        body=AnalyzeDocumentRequest(bytes_source=file_bytes),
    )
    result = poller.result()
    doc = result.documents[0] if result.documents else None
    shaped = {
        "doc_type": model_id,
        "raw_text_preview": (result.content[:400] + "...") if result.content else "",
        "fields": {},
        "line_items": [],
    }
    if doc and doc.fields:
        for k, v in doc.fields.items():
            if v and v.content:
                shaped["fields"][k] = (v.content, v.confidence or 0)
    return shaped


# ─── UI ──────────────────────────────────────────────────────────────────
def render():
    live = is_reading_live()
    sense_header("reading", live)

    concept_box(
        "What you're about to see",
        "ARIA's Reading sense does <b>information extraction</b>, not "
        "just OCR. Generic OCR gives you a wall of text. Document "
        "Intelligence understands the <b>structure</b> — it knows where "
        "the invoice number lives, where the total is, what's a line "
        "item. Azure ships prebuilt models for common documents "
        "(invoice, receipt, ID, business card) so you don't have to "
        "train anything for the common cases.",
    )

    st.markdown("##### Pick a document to analyze")
    choice = st.radio(
        "Document",
        ["📄 Sample invoice", "🧾 Sample receipt", "📁 Upload your own"],
        horizontal=True,
        label_visibility="collapsed",
    )

    uploaded = None
    model_id = "prebuilt-invoice"
    if choice.startswith("📄"):
        mock = _MOCK_INVOICE
        model_id = "prebuilt-invoice"
    elif choice.startswith("🧾"):
        mock = _MOCK_RECEIPT
        model_id = "prebuilt-receipt"
    else:
        uploaded = st.file_uploader(
            "Upload a PDF, JPG, or PNG",
            type=["pdf", "jpg", "jpeg", "png"],
        )
        model_id = st.selectbox(
            "Which prebuilt model?",
            ["prebuilt-invoice", "prebuilt-receipt", "prebuilt-idDocument",
             "prebuilt-businessCard", "prebuilt-layout", "prebuilt-read"],
        )
        mock = _MOCK_INVOICE

    # Preview the document text (mock mode)
    if not uploaded:
        with st.expander("👀 What the document looks like (text preview)", expanded=False):
            st.code(mock["raw_text_preview"], language="text")

    if st.button("📖 Extract with ARIA's Reading sense", type="primary"):
        with st.spinner("ARIA is reading..."):
            if live and uploaded:
                try:
                    result = _live_extract(uploaded.read(), model_id)
                except Exception as e:
                    st.error(f"Document Intelligence call failed: {e}")
                    result = mock
            else:
                time.sleep(1.0)
                result = mock

        # ── Show extracted fields as a clean table ──
        st.markdown("##### 🗂️ Extracted fields")
        if result["fields"]:
            field_rows = [
                {"Field": k, "Value": v[0], "Confidence": f"{v[1]:.0%}"}
                for k, v in result["fields"].items()
            ]
            st.dataframe(pd.DataFrame(field_rows), use_container_width=True,
                         hide_index=True)
        else:
            st.caption("No structured fields extracted.")

        # ── Line items ──
        if result.get("line_items"):
            st.markdown("##### 📋 Line items")
            st.dataframe(pd.DataFrame(result["line_items"]),
                         use_container_width=True, hide_index=True)

        st.caption(
            "💡 Each field has its own confidence. Below ~0.7, you'd "
            "typically send the document for human review."
        )

    # ── Code snippet ──
    with st.expander("📝 The code (Azure AI Document Intelligence SDK)"):
        st.code(
            '''from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.ai.documentintelligence.models import AnalyzeDocumentRequest
from azure.core.credentials import AzureKeyCredential
import os

client = DocumentIntelligenceClient(
    endpoint   = os.getenv("AZURE_DOCINTEL_ENDPOINT"),
    credential = AzureKeyCredential(os.getenv("AZURE_DOCINTEL_KEY")),
)

with open("invoice.pdf", "rb") as f:
    file_bytes = f.read()

poller = client.begin_analyze_document(
    model_id = "prebuilt-invoice",            # no training needed
    body     = AnalyzeDocumentRequest(bytes_source=file_bytes),
)
result = poller.result()

doc = result.documents[0]
print("Invoice #:", doc.fields["InvoiceId"].content)
print("Total   :", doc.fields["InvoiceTotal"].content)
''',
            language="python",
        )

    concept_box(
        "AI-901 takeaway",
        "Expect questions on: the difference between <b>OCR</b> "
        "(just text) and <b>Document Intelligence</b> (text + structure "
        "+ named fields), the existence of <b>prebuilt models</b> "
        "(invoice, receipt, ID, business card, layout, read), and that "
        "you can train a <b>custom model</b> when your forms don't "
        "match a prebuilt one.",
    )
