"""Render the still media (video thumbnail, dev.to and Medium covers) from the video's first scene.

Each still is the opening scene of the narrated video in its final state: title, the three app
cards and their mini charts drawn from the projects' computed outputs (see scenes.s_open). SA
Design System 2.0 throughout: colors and fonts come from shared/design_tokens/sa_tokens.json and
the logo is the original C2 mono-reversed SVG.

    python docs/media/source/render_stills.py
"""

from __future__ import annotations

import asyncio
import sys
import tempfile
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scenes  # noqa: E402

from fintech_lab.shared.browser_cdp import close, open_page  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "docs" / "media"
DESIGN_W = 1920  # the scene is laid out on a 1920 px wide canvas
JOBS = [  # (file, width, height, canvas height); dev.to is wider than 16:9, so a shorter canvas
    ("video/thumbnail_1920x1080.png", 1920, 1080, 1080),
    ("cover/cover_medium_1400x788.png", 1400, 788, 1080),
    ("cover/cover_devto_1000x420.png", 1000, 420, 806),
]
# the title block and each card are centered vertically on the canvas, measured in the page
CENTER = ("document.querySelectorAll('.layer > .abs').forEach(e => {"
          " const r = e.getBoundingClientRect();"
          " e.style.top = (parseFloat(e.style.top) + (innerHeight - r.height) / 2 - r.top) + 'px';"
          "}); true")
SETTLED = 20.0  # seconds: every entrance animation of the scene has finished by then


async def main() -> None:
    beats = {name: 0.0 for name, _ in scenes.BEATS[0]}
    html = scenes.page(0, beats, [], SETTLED + 1, {}, False)
    proc, profile, cdp = await open_page(9361, "stills")
    try:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "open.html"
            src.write_text(html, encoding="utf-8")
            for name, w, h, canvas_h in JOBS:
                await cdp("Emulation.setDeviceMetricsOverride", width=DESIGN_W, height=canvas_h,
                          deviceScaleFactor=w / DESIGN_W, mobile=False)
                await cdp("Page.navigate", url=src.as_uri())
                await asyncio.sleep(1.5)
                await cdp.js("Promise.all([document.fonts.ready, ...[...document.images]"
                             ".map(i => i.decode())]).then(() => true)")
                await cdp.js(f"seek({SETTLED}); document.getElementById('tick').remove(); true")
                await cdp.js(CENTER)
                await asyncio.sleep(0.3)
                out = OUT / name
                out.parent.mkdir(parents=True, exist_ok=True)
                await cdp.shot(out)
                with Image.open(out) as im:  # device-pixel rounding can leave a 1 px gap
                    size = im.size
                    fixed = None if size == (w, h) else im.convert("RGB").resize(
                        (w, h), Image.LANCZOS)
                if fixed is not None:
                    fixed.save(out)
                print(f"{name}: {w}x{h} (captured {size[0]}x{size[1]})")
    finally:
        close(proc, profile)


if __name__ == "__main__":
    asyncio.run(main())
