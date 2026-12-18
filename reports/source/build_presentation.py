"""Presentation slides (presentation/slides/*.html + deck.css) -> reports/PGroup13_Presentation.pdf, one page per slide, speaker notes left out."""
import json, re, sys
from pathlib import Path
from weasyprint import HTML
here = Path(__file__).parent
deck = here / "presentation"; figs = here.parent / "figures" / "slides"
out = sys.argv[1] if len(sys.argv) > 1 else str(here.parent / "PGroup13_Presentation.pdf")
blobs = {"de61ad3639a57777faa6a9149a985cc5": "fig01_daily_consumption.png", "31fdcb10fbfffdb250b3e4fb72f3ee36": "fig02_hour_weekday_heatmap.png",
         "edfe39b7f418cc10c83828b54126828d": "fig04_holiday_drop.png", "407cb4c4376ce45efe8904a97b9f2585": "fig05_temperature_u_shape.png",
         "d2ddcd66cd7e3bbe3b3e12da5732e06b": "fig06_model_comparison.png", "a613d53188095575c5c692e1e41e7bca": "fig07_feature_selection.png",
         "f6e29847bf15e3fd40b97dff613ae88e": "fig08_ensemble_size.png", "b8c7d801e63631965a5b5ddec53b85b6": "fig10_error_level.png",
         "479c71d496897f286960f707c962af67": "fig12_rq4_r2.png", "6e3446b9138f0c08b1276428b33e8c1d": "fig09_sample_weeks.png"}
index = json.loads((deck / "deck.json").read_text())
css = (deck / "deck.css").read_text()
pages = []
for sid in index["order"]:
    h = (deck / "slides" / f"{sid}.html").read_text()
    h = re.sub(r"<aside>.*?</aside>", "", h, flags=re.S)
    h = re.sub(r'/_blob/([0-9a-f]{32})', lambda m: (figs / blobs[m.group(1)]).as_uri(), h)
    pages.append(h)
extra = """@page { size: 1920px 1080px; margin: 0; }
html, body { margin: 0; padding: 0; }
section { width: 1920px; height: 1080px; position: relative; overflow: hidden; page-break-after: always; }
/* the PDF engine ignores flex gaps and auto margins: spell them out */
.rq { display: block; }
.rq p { margin: 0 0 24px; }
.points .point { margin-bottom: 56px; }
.cards .card { margin-right: 24px; }
.cards .card:last-child { margin-right: 0; }
.split .side { margin-right: 64px; }
.cols > div { margin-right: 64px; }
.cols > div:last-child { margin-right: 0; }
.team div { margin-right: 48px; }
.cover .team { position: absolute; left: 128px; bottom: 160px; }
.closing .thanks { position: absolute; left: 128px; bottom: 160px; width: 1664px; }
.thanks h3 { margin-right: 32px; white-space: nowrap; flex: none; }
.thanks p { flex: 1; }
"""
html = f"<!doctype html><html><head><meta charset='utf-8'><style>{css}\n{extra}</style></head><body>{''.join(pages)}</body></html>"
HTML(string=html).write_pdf(out)
print("wrote", out, len(pages), "slides")
