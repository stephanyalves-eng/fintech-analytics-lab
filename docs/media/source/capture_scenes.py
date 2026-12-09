"""Capture the dashboard states the video zooms into, at 2x pixel density, with element boxes.

Each shot is a real screen of a running dashboard (or the P2 one-pager). Next to the PNG a JSON file
stores the on-screen box (CSS px) of every element the video highlights, so highlight frames and
camera moves land on the real numbers instead of on hand-placed coordinates.

    python docs/media/source/capture_scenes.py p1        # needs P1 on :8501
    python docs/media/source/capture_scenes.py p2 p3 onepager
"""

from __future__ import annotations

import asyncio
import base64
import json
import sys

from record_apps import HELPERS, ROOT, WORK

from fintech_lab.shared.browser_cdp import close, open_page

OUT = WORK / "shots"
FIND = """
window.__el = (txt, root = document) => {          // smallest visible element containing txt
  let best = null, area = 1e12;
  for (const e of root.querySelectorAll('body *')) {
    if (!e.innerText || !e.innerText.includes(txt)) continue;
    const r = e.getBoundingClientRect(), a = r.width * r.height;
    if (a > 0 && a < area) { area = a; best = e; }
  }
  return best;
};
window.__plot = txt => [...document.querySelectorAll('.js-plotly-plot')]
  .find(p => p.textContent.includes(txt));
window.__metric = txt => __el(txt)?.closest('[data-testid="stMetric"]');
window.__show = (e, top) => { const s = __scroller();
  s.scrollTop += e.getBoundingClientRect().top - top; };
"""
ONEPAGER = (ROOT / "projects/02-tpv-revenue-forecasting/reports/executive_one_pager.html").as_uri()

# app: [(shot, url, viewport (w, h) or None for 1920x1080, setup js, {target: js -> element})]
SHOTS = {
    "p1": [
        ("p1_overview", "http://localhost:8501", None, "", {
            "kpi_success": "__metric('80.6%')",
            "kpi_attempts": "__el('M01 = 500,000 attempts')",
            "trend": "__plot('Payment success vs attempt')"}),
        ("p1_errors", "http://localhost:8501", None,
         "__tab('Acquirer Performance'); await new Promise(r => setTimeout(r, 2500));"
         "__show(__plot('Technical error rate'), 90);", {
             "errors": "__plot('Technical error rate')",
             "panels": "all:__plot('Technical error rate').querySelectorAll('.nsewdrag')",
             "peaks": "all:__plot('Technical error rate').querySelectorAll('.shapelayer path')"}),
    ],
    "p2": [
        ("p2_closing", "http://localhost:8503", None, "", {
            "kpi_tpv": "__metric('28,142,909')",
            "plans": "__plot('Budget v1')",
            "bars": "all:__plot('Budget v1').querySelectorAll('.bars path')"}),
    ],
    "p3": [
        ("p3_overview", "http://localhost:8502", None, "", {
            "tabs": "document.querySelector('[role=tablist]')",
            "body": "document.querySelector('[role=tabpanel]:not([hidden])')",
            "lock": "__el('Lock:').closest('li')"}),
        ("p3_results", "http://localhost:8502", None,
         "__tab('Results'); await new Promise(r => setTimeout(r, 2500));", {
             "kpi_diff": "__metric('+2.74')",
             "ci": "__plot('percentage points')"}),
        ("p3_guardrails", "http://localhost:8502", None,
         "__tab('Guardrails'); await new Promise(r => setTimeout(r, 2500));", {
             "panel": "document.querySelector('[role=tabpanel]:not([hidden])')",
             "chart": "__plot('Degradation')",
             "table": "document.querySelector("
                      "'[role=tabpanel]:not([hidden]) [data-testid=stDataFrame]')"}),
        ("p3_srm", "http://localhost:8502", None,
         "__radio('srm'); await new Promise(r => setTimeout(r, 6000));"
         "__tab('Decision'); await new Promise(r => setTimeout(r, 2500));", {
             "banner": "__el('Result is INVALID')",
             "verdict": "__el('INVALID · section 8')"}),
    ],
    "onepager": [
        ("onepager", ONEPAGER, (1100, None), "", {
            "kpi_tpv": "__el('vs budget v1 +53.0%').parentElement",
            "bars": "__el('TPV: actual vs plans').nextElementSibling",
            "alerts": "__el('Ex-ante alerts at the cut-off').nextElementSibling"}),
    ],
}


async def capture(app: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    proc, profile, cdp = await open_page(9372, f"scenes_{app}")
    try:
        for name, url, vp, setup, targets in SHOTS[app]:
            w, h = vp or (1920, 1080)
            await cdp("Emulation.setDeviceMetricsOverride", width=w, height=h or 1080,
                      deviceScaleFactor=2, mobile=False)
            await cdp("Page.navigate", url=url)
            if url.startswith("http"):
                await cdp.settle()
            else:
                await asyncio.sleep(2)
            await cdp.js(HELPERS + FIND + "true")
            if setup:
                await cdp.js(f"(async () => {{ {setup} }})()")
            if h is None:  # full-page document: grow the viewport to the page height
                h = int(await cdp.js("document.documentElement.scrollHeight"))
                await cdp("Emulation.setDeviceMetricsOverride", width=w, height=h,
                          deviceScaleFactor=2, mobile=False)
            await asyncio.sleep(1.5)
            await cdp.js("document.fonts.ready.then(() => true)")
            boxes = {}
            box = "r => [r.x, r.y, r.width, r.height]"
            for key, expr in targets.items():
                if expr.startswith("all:"):  # every matching element, e.g. the bars of a chart
                    boxes[key] = await cdp.js(f"[...{expr[4:]}].map(e => ({box})"
                                              "(e.getBoundingClientRect()))")
                else:
                    boxes[key] = await cdp.js(f"(() => {{ const e = {expr}; if (!e) return null;"
                                              f" return ({box})(e.getBoundingClientRect()); }})()")
            r = await cdp("Page.captureScreenshot", format="png")
            (OUT / f"{name}.png").write_bytes(base64.b64decode(r["data"]))
            (OUT / f"{name}.json").write_text(json.dumps({"size": [w, h], "boxes": boxes},
                                                         indent=1), encoding="utf-8")
            print(name, json.dumps(boxes)[:300])
    finally:
        close(proc, profile)


if __name__ == "__main__":
    for a in sys.argv[1:] or list(SHOTS):
        asyncio.run(capture(a))
