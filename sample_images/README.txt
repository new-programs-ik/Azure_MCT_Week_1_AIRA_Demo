ARIA — Eyes tab sample images
=============================

Drop your own REAL demo photos in THIS folder to replace the
auto-generated placeholder boxes in the Eyes (Computer Vision) tab.

Use these EXACT filenames (the part before the dot must match):

    warehouse.jpg     ← shown for the "📦 Warehouse (sample)" option
    container.jpg     ← shown for the "🚢 Container (sample)" option

Accepted extensions:  .jpg  .jpeg  .png  .webp
(If you have a .png, just name it warehouse.png — the app finds it.)

Rules of thumb for good demo photos:
  • Landscape orientation looks best (roughly 4:3 or 16:9).
  • Keep them under ~4 MB each (Azure Vision limit is 4 MB anyway).
  • Pick photos with clear objects + some text/labels visible —
    that way the caption, tags, object boxes AND OCR all have
    something to find when you run a LIVE Azure analysis.

If a file is missing or unreadable, the app automatically falls
back to the generated placeholder, so it will never crash.

Tip: the mock caption/tags/objects shown in DEMO mode are fixed
text (they describe a generic warehouse / container), so they may
not perfectly match your photo until you switch the Eyes sense to
LIVE Azure. That's expected — DEMO mode is just for showing the UI.
