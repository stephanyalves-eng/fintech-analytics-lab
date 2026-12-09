"""Render the still media (video thumbnail, dev.to and Medium covers) from HTML.

SA Design System 2.0: colors and fonts come from shared/design_tokens/sa_tokens.json, the logo
is the original C2 mono-reversed SVG (no recolor or redraw), and the images are real dashboard
screenshots from projects/*/assets/screenshots.

    python docs/media/source/render_stills.py
"""

from __future__ import annotations

import asyncio
import tempfile
from pathlib import Path

from PIL import Image

from fintech_lab.shared.brand import (
    ASSETS,
    DARK,
    FONT_BODY,
    FONT_DISPLAY,
    GOOGLE_FONTS_URL,
    PALETTE,
)
from fintech_lab.shared.browser_cdp import close, open_page

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "docs" / "media"
# (label, screenshot, crop box on the 1440 px capture: the main column with title and chart)
SHOTS = [
    ("Payments", "projects/01-payment-intelligence/assets/screenshots/"
     "03_acquirer_performance_desktop.png", (360, 60, 1380, 720)),
    ("Forecasting", "projects/02-tpv-revenue-forecasting/assets/screenshots/"
     "01_closing_desktop.png", (360, 60, 1380, 900)),
    ("A/B testing", "projects/03-experimentation-lab/assets/screenshots/"
     "03_results_desktop.png", (360, 60, 1380, 780)),
]
LOGO = (ASSETS / "SA-C2-editorial-mono-reversed.svg").as_uri()


def crops(tmp: Path) -> list[tuple[str, Path]]:
    """Crop each real screenshot to its main column (no redraw, no retouching)."""
    out = []
    for i, (label, rel, box) in enumerate(SHOTS):
        dst = tmp / f"crop_{i}.png"
        Image.open(ROOT / rel).crop(box).save(dst)
        out.append((label, dst))
    return out


def page(w: int, h: int, layout: str, shots: list[tuple[str, Path]]) -> str:
    s = w / 1920  # every size is designed at 1920 px wide and scaled
    if layout == "thumb":  # one large real screen, cropped to the chart area
        right = f'<figure class="hero"><img src="{shots[0][1].as_uri()}" alt=""></figure>'
        sub = "Payments, forecasting and A/B testing, built on synthetic data"
    else:  # cover: the three projects side by side, each named
        right = "".join(f'<figure class="card"><img src="{p.as_uri()}" alt=""><figcaption>{n}'
                        "</figcaption></figure>" for n, p in shots)
        sub = "Three fintech analytics projects with reproducible code and synthetic data"
    return f"""<!doctype html><html><head><meta charset="utf-8">
<style>
@import url('{GOOGLE_FONTS_URL}');
*{{box-sizing:border-box;margin:0}}
body{{width:{w}px;height:{h}px;overflow:hidden;background:{DARK["canvas"]};color:{DARK["text"]};
font-family:{FONT_BODY};display:flex;align-items:center;gap:{80 * s}px;padding:0 {110 * s}px}}
.left{{flex:0 0 {760 * s}px}}
.brand{{display:flex;align-items:center;gap:{18 * s}px;margin-bottom:{70 * s}px}}
.brand img{{width:{72 * s}px;height:{72 * s}px}}
.brand span{{font-size:{24 * s}px;color:{DARK["muted"]};line-height:1.3}}
.brand b{{display:block;font-family:{FONT_DISPLAY};font-weight:500;font-size:{30 * s}px;
color:{DARK["text"]}}}
h1{{font-family:{FONT_DISPLAY};font-weight:500;font-size:{118 * s}px;line-height:1.02;
letter-spacing:-0.02em}}
.rule{{width:{88 * s}px;height:{4 * s}px;background:{PALETTE["mineral-bronze"]};
margin:{44 * s}px 0}}
p{{font-size:{36 * s}px;line-height:1.35;color:{DARK["muted"]};max-width:{700 * s}px}}
.tag{{display:inline-block;margin-top:{48 * s}px;border:{2 * s}px solid {PALETTE["mineral-bronze"]};
border-radius:999px;padding:{8 * s}px {22 * s}px;font-size:{22 * s}px;font-weight:600;
color:{DARK["text"]};letter-spacing:0.04em}}
.right{{flex:1;display:flex;gap:{24 * s}px;align-items:center;height:100%}}
figure img{{display:block;width:100%;object-fit:cover;object-position:left top;
background:{PALETTE["ivory-2"]};border-radius:{6 * s}px}}
.hero{{width:100%}} .hero img{{height:auto}}
.card{{flex:1;display:flex;flex-direction:column;gap:{16 * s}px}}
.card img{{height:{(560 if layout == "cover_tall" else 520) * s}px}}
figcaption{{color:{DARK["text"]};font-size:{26 * s}px;font-weight:500}}
</style></head><body>
<div class="left">
<div class="brand"><img src="{LOGO}" alt="SA logo">
<span><b>Stephany Alves</b>Signal &amp; Structure</span></div>
<h1>Fintech Analytics Lab</h1><div class="rule"></div><p>{sub}</p>
<span class="tag">SYNTHETIC DATA</span></div>
<div class="right">{right}</div></body></html>"""


JOBS = [  # (file, width, height, layout)
    ("video/thumbnail_1920x1080.png", 1920, 1080, "thumb"),
    ("cover/cover_devto_1000x420.png", 1000, 420, "cover"),
    ("cover/cover_medium_1400x788.png", 1400, 788, "cover_tall"),
]


async def main() -> None:
    proc, profile, cdp = await open_page(9361, "stills")
    try:
        with tempfile.TemporaryDirectory() as tmp:
            shots = crops(Path(tmp))
            for name, w, h, layout in JOBS:
                html = Path(tmp) / "page.html"
                html.write_text(page(w, h, layout, shots), encoding="utf-8")
                await cdp("Emulation.setDeviceMetricsOverride", width=w, height=h,
                          deviceScaleFactor=1, mobile=False)
                await cdp("Page.navigate", url=html.as_uri())
                await asyncio.sleep(1)
                await cdp.js("document.fonts.ready.then(() => true)")
                await asyncio.sleep(0.5)
                out = OUT / name
                out.parent.mkdir(parents=True, exist_ok=True)
                await cdp.shot(out)
    finally:
        close(proc, profile)


if __name__ == "__main__":
    asyncio.run(main())
