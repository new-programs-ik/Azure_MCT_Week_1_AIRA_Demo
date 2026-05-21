"""
👁️ EYES — Computer Vision (Azure AI Vision)

What this tab teaches (AI-901 alignment):
─────────────────────────────────────────
• How an image becomes data a model can reason about
• Common vision tasks: classification, object detection, captioning, OCR
• CNNs vs vision transformers (1-paragraph intuition)
• Which Azure service does which job

In ARIA's body, the Eyes look at an image (a photo of a damaged
container, a barcode on a package, a face) and turn what they see
into structured data the Brain can act on.
"""
import io
import time
import streamlit as st
from PIL import Image, ImageDraw, ImageFont

from utils.styles import sense_header, concept_box, PRIMARY
from utils.config import eyes_config, is_eyes_live


# ─── Mock results — instructor demo without Azure ────────────────────────
_MOCK_VISION_RESULTS = {
    "warehouse": {
        "caption": "A man wearing a hi-vis vest standing in a warehouse "
                   "next to stacked cardboard boxes.",
        "caption_confidence": 0.94,
        "tags": [
            ("person", 0.99), ("warehouse", 0.97), ("box", 0.95),
            ("indoor", 0.93), ("safety", 0.88), ("logistics", 0.81),
        ],
        "objects": [
            {"label": "person", "box": (210, 80, 360, 420), "confidence": 0.96},
            {"label": "box",    "box": (380, 220, 560, 410), "confidence": 0.91},
            {"label": "box",    "box": (570, 240, 720, 410), "confidence": 0.88},
        ],
        "ocr": ["FRAGILE", "CON-4471", "↑ THIS WAY UP"],
    },
    "container": {
        "caption": "A blue shipping container with the door slightly open.",
        "caption_confidence": 0.89,
        "tags": [
            ("container", 0.98), ("shipping", 0.95), ("blue", 0.92),
            ("metal", 0.86), ("outdoor", 0.83),
        ],
        "objects": [
            {"label": "container", "box": (60, 100, 690, 460), "confidence": 0.95},
        ],
        "ocr": ["MSCU-7849213", "MAX GROSS 30480KG", "TARE 3850KG"],
    },
    "default": {
        "caption": "An image uploaded by the user.",
        "caption_confidence": 0.50,
        "tags": [("object", 0.70), ("photo", 0.65)],
        "objects": [],
        "ocr": [],
    },
}


def _pick_mock(image_label: str) -> dict:
    key = image_label.lower()
    for k, v in _MOCK_VISION_RESULTS.items():
        if k in key:
            return v
    return _MOCK_VISION_RESULTS["default"]


# ─── Generate sample images on the fly (no need to bundle binaries) ──────
def _make_sample_image(label: str, size=(800, 500)) -> Image.Image:
    """Create a labeled placeholder so the demo always has something to analyze."""
    palettes = {
        "warehouse": [(60, 80, 100), (180, 160, 130)],
        "container": [(30, 70, 130), (90, 130, 180)],
        "package":   [(160, 120, 80), (200, 170, 130)],
    }
    colors = palettes.get(label, [(80, 80, 100), (140, 140, 160)])
    img = Image.new("RGB", size, colors[0])
    draw = ImageDraw.Draw(img)
    # Gradient-ish bands
    for i in range(0, size[1], 4):
        shade = int(colors[1][0] + (i / size[1]) * 30)
        draw.line([(0, i), (size[0], i)], fill=(shade, shade - 10, shade - 30))
    # Title
    try:
        font_lg = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 48)
        font_sm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
    except Exception:
        font_lg = ImageFont.load_default()
        font_sm = ImageFont.load_default()
    draw.text((40, 40), f"📷 Sample: {label.title()}", fill="white", font=font_lg)
    draw.text((40, 110),
              "ARIA's Eyes will analyze this image",
              fill=(230, 230, 230), font=font_sm)
    # A few mock objects so bounding boxes look real
    if label == "warehouse":
        draw.rectangle([210, 80, 360, 420], outline="#FFD700", width=4)
        draw.rectangle([380, 220, 560, 410], outline="#FFD700", width=4)
        draw.rectangle([570, 240, 720, 410], outline="#FFD700", width=4)
    elif label == "container":
        draw.rectangle([60, 100, 690, 460], outline="#FFD700", width=4)
    return img


# ─── Load a REAL sample photo if present, else fall back to placeholder ──
# Drop your own photos in  aria_app/sample_images/  named exactly:
#     warehouse.jpg   (or .jpeg / .png)
#     container.jpg   (or .jpeg / .png)
# If the file is missing, the generated placeholder is used instead,
# so the app never breaks.
import os

_SAMPLE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "sample_images")


def _load_sample_image(label: str) -> Image.Image:
    """Return a real photo from sample_images/ if it exists, else a placeholder."""
    for ext in (".jpg", ".jpeg", ".png", ".webp"):
        path = os.path.join(_SAMPLE_DIR, label + ext)
        if os.path.exists(path):
            try:
                return Image.open(path).convert("RGB")
            except Exception:
                pass  # corrupt/unreadable -> fall through to placeholder
    return _make_sample_image(label)


def _draw_boxes(img: Image.Image, objects: list[dict]) -> Image.Image:
    """Overlay bounding boxes returned by the vision service."""
    out = img.copy()
    draw = ImageDraw.Draw(out)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    except Exception:
        font = ImageFont.load_default()
    for obj in objects:
        x0, y0, x1, y1 = obj["box"]
        draw.rectangle([x0, y0, x1, y1], outline="#00B7C3", width=4)
        label = f"{obj['label']}  {obj['confidence']:.0%}"
        draw.rectangle([x0, y0 - 26, x0 + len(label) * 11 + 12, y0],
                       fill="#00B7C3")
        draw.text((x0 + 6, y0 - 24), label, fill="white", font=font)
    return out


# ─── Live call ───────────────────────────────────────────────────────────
def _live_analyze(image_bytes: bytes) -> dict:
    """Call Azure AI Vision Image Analysis 4.0 and shape the response."""
    from azure.ai.vision.imageanalysis import ImageAnalysisClient
    from azure.ai.vision.imageanalysis.models import VisualFeatures
    from azure.core.credentials import AzureKeyCredential

    cfg = eyes_config()
    client = ImageAnalysisClient(
        endpoint=cfg["endpoint"],
        credential=AzureKeyCredential(cfg["key"]),
    )
    result = client.analyze(
        image_data=image_bytes,
        visual_features=[
            VisualFeatures.CAPTION,
            VisualFeatures.TAGS,
            VisualFeatures.OBJECTS,
            VisualFeatures.READ,
        ],
    )
    shaped = {
        "caption": result.caption.text if result.caption else "",
        "caption_confidence": result.caption.confidence if result.caption else 0,
        "tags": [(t.name, t.confidence) for t in (result.tags.list if result.tags else [])],
        "objects": [],
        "ocr": [],
    }
    if result.objects:
        for o in result.objects.list:
            b = o.bounding_box
            shaped["objects"].append({
                "label": o.tags[0].name if o.tags else "object",
                "confidence": o.tags[0].confidence if o.tags else 0,
                "box": (b.x, b.y, b.x + b.width, b.y + b.height),
            })
    if result.read:
        for block in result.read.blocks:
            for line in block.lines:
                shaped["ocr"].append(line.text)
    return shaped


# ─── UI ──────────────────────────────────────────────────────────────────
def render():
    live = is_eyes_live()
    sense_header("eyes", live)

    concept_box(
        "What you're about to see",
        "ARIA's Eyes use a <b>computer vision</b> model to turn an image "
        "into structured data: a one-sentence <b>caption</b>, a list of "
        "<b>tags</b>, the <b>objects</b> in the picture (with bounding "
        "boxes), and any <b>text</b> found in the image (OCR). All four "
        "come from a single Azure AI Vision call.",
    )

    # ── Image source ──────────────────────────────────────────────────
    src = st.radio(
        "Pick an image to analyze",
        ["📦 Warehouse (sample)", "🚢 Container (sample)", "📁 Upload your own"],
        horizontal=True,
    )

    uploaded = None
    label = "warehouse"
    if src.startswith("📦"):
        label = "warehouse"
        img = _load_sample_image("warehouse")
    elif src.startswith("🚢"):
        label = "container"
        img = _load_sample_image("container")
    else:
        uploaded = st.file_uploader("Upload an image", type=["jpg", "jpeg", "png"])
        img = Image.open(uploaded) if uploaded else None
        label = "uploaded"

    if img is None:
        st.info("Upload an image to analyze, or pick a sample above.")
        return

    st.image(img, caption="Input image", use_container_width=True)

    # ── Run ────────────────────────────────────────────────────────────
    if st.button("👁 Analyze with ARIA's Eyes", type="primary"):
        with st.spinner("ARIA is looking..."):
            if live:
                buf = io.BytesIO()
                img.convert("RGB").save(buf, format="JPEG")
                try:
                    result = _live_analyze(buf.getvalue())
                except Exception as e:
                    st.error(f"Azure AI Vision call failed: {e}")
                    st.info("Falling back to demo result.")
                    result = _pick_mock(label)
            else:
                time.sleep(0.8)
                result = _pick_mock(label)

        # ── Display result ──
        st.markdown("##### 📝 Caption")
        st.success(
            f"\"{result['caption']}\"  "
            f"*(confidence {result['caption_confidence']:.0%})*"
        )

        c1, c2 = st.columns([2, 1])
        with c1:
            st.markdown("##### 🎯 Objects detected")
            if result["objects"]:
                annotated = _draw_boxes(img, result["objects"])
                st.image(annotated, use_container_width=True)
            else:
                st.caption("No objects detected.")

        with c2:
            st.markdown("##### 🏷️ Tags")
            for tag, conf in result["tags"][:10]:
                st.progress(conf, text=f"{tag}  ({conf:.0%})")

            st.markdown("##### 🔤 Text in image (OCR)")
            if result["ocr"]:
                for line in result["ocr"]:
                    st.code(line, language=None)
            else:
                st.caption("No text found.")

    # ── Code snippet ──
    with st.expander("📝 The code that powers this tab (Azure AI Vision SDK)"):
        st.code(
            '''from azure.ai.vision.imageanalysis import ImageAnalysisClient
from azure.ai.vision.imageanalysis.models import VisualFeatures
from azure.core.credentials import AzureKeyCredential
import os

client = ImageAnalysisClient(
    endpoint   = os.getenv("AZURE_VISION_ENDPOINT"),
    credential = AzureKeyCredential(os.getenv("AZURE_VISION_KEY")),
)

with open("container.jpg", "rb") as f:
    image_bytes = f.read()

result = client.analyze(
    image_data      = image_bytes,
    visual_features = [
        VisualFeatures.CAPTION,
        VisualFeatures.TAGS,
        VisualFeatures.OBJECTS,
        VisualFeatures.READ,        # this one is OCR
    ],
)

print("Caption:", result.caption.text)
for tag in result.tags.list:
    print(f"  tag: {tag.name}  ({tag.confidence:.0%})")
''',
            language="python",
        )

    concept_box(
        "AI-901 takeaway",
        "Expect questions on: <b>which Azure service</b> does image "
        "analysis (answer: <b>Azure AI Vision</b>), the difference "
        "between <b>image classification</b> (one label for the whole "
        "image) and <b>object detection</b> (labels + bounding boxes), "
        "and that <b>OCR / Read</b> is part of the same Vision service.",
    )
