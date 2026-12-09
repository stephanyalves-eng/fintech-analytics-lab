# ruff: noqa: E501  (HTML templates read better unwrapped)
"""Animated scenes of the project video, as HTML pages driven by a deterministic clock.

Every scene is one page with ``window.seek(t)``: given the scene time in seconds it sets the state of
every element, so build_video.py can capture exact frames at 30 fps. Elements enter on "beats", the
moments the narration reaches a phrase (measured from the audio), so each topic appears as it is
spoken. Screens are real 2x captures of the dashboards (capture_scenes.py) with the boxes of the
elements that the camera zooms into and highlights. Every number on screen comes from a committed
report (see video/narration_script.md). Colors and fonts come from the SA design tokens.
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

from fintech_lab.shared.brand import (
    ASSETS,
    DARK,
    FONT_BODY,
    FONT_DISPLAY,
    GOOGLE_FONTS_URL,
    PALETTE,
    SERIES,
)

W, H = 1920, 1080
P = PALETTE
LOGO_REV = (ASSETS / "SA-C2-editorial-mono-reversed.svg").as_uri()

# Phrases that trigger animations, per narration segment (a finer grid than the subtitle cues).
BEATS = [
    [("intro", "Fintech teams make three recurring calls."),
     ("q1", "Where do payments fail?"),
     ("q2", "Where will the quarter close?"),
     ("q3", "Is a checkout change safe to launch?"),
     ("code", "This lab answers each one with reproducible code"),
     ("synth", "and clearly labeled synthetic data.")],
    [("local", "Everything runs locally"),
     ("stack", "on Python, SQL and DuckDB,"),
     ("seeds", "with fixed seeds,"),
     ("tests", "tested pipelines"),
     ("denom", "and an explicit denominator for every metric.")],
    [("name", "Payment Intelligence reviews"),
     ("attempts", "five hundred thousand payment attempts."),
     ("success", "Payment success is eighty point six percent,"),
     ("acq", "and one Brazilian acquirer's technical errors"),
     ("peak", "more than double at the evening peak."),
     ("reroute", "Rerouting retries approves more payments in some cases,"),
     ("margin", "but the margin effect is often negative or uncertain.")],
    [("froze", "The forecasting cockpit froze its champion models"),
     ("holdout", "before the holdout quarter."),
     ("actual", "Actual TPV reached twenty-eight point one million."),
     ("budget", "The budget missed by thirty-five percent"),
     ("fcst", "and the forecast by twenty,"),
     ("onepager", "and the one-page report shows both gaps.")],
    [("lock", "The A/B Testing Lab locks its protocol"),
     ("before", "before any analysis."),
     ("five", "Across five scenarios,"),
     ("launch", "it recommends launch only when conversion rises two point seven points"),
     ("guard", "with every guardrail intact,"),
     ("srm", "and it marks a sample ratio mismatch as invalid.")],
    [("title", "Fintech Analytics Lab."),
     ("motto", "Synthetic data, real methods."),
     ("sign", "Signal and Structure.")],
]

CSS = """@import url('__FONTS__');
*{box-sizing:border-box;margin:0;padding:0}
body{width:1920px;height:1080px;overflow:hidden;background:__CANVAS__;font-family:__BODY__;
color:__TEXT__;-webkit-font-smoothing:antialiased}
.layer{position:absolute;inset:0;overflow:hidden}
.dark{background:__CANVAS__;color:__TEXT__}
.light{background:__IVORY__;color:__INK__}
.cam{position:absolute;left:0;top:0;transform-origin:0 0}
.cam img{display:block}
.paper{box-shadow:0 30px 80px rgba(0,0,0,.35)}
.hl{position:absolute;border:3px solid __BRONZE__;border-radius:8px;
box-shadow:0 0 0 4000px rgba(6,64,43,.42)}
.hl.ring{box-shadow:none}
.serif{font-family:__DISPLAY__;font-weight:500;letter-spacing:-0.015em}
.abs{position:absolute}
.callout{position:absolute;background:__CANVAS__;color:__TEXT__;border-radius:14px;
padding:28px 36px 30px;box-shadow:0 24px 60px rgba(0,0,0,.35);border-top:5px solid __BRONZE__}
.callout .big{font-family:__DISPLAY__;font-weight:500;font-size:104px;line-height:1;
letter-spacing:-0.02em}
.callout .lab{font-size:28px;line-height:1.3;color:__MUTED__;margin-top:12px}
.callout .lab b{color:__TEXT__;font-weight:600}
.chip{position:absolute;top:36px;right:44px;background:__CANVAS__;color:__TEXT__;
border-radius:999px;padding:10px 24px;font-size:24px;font-weight:600}
.chip i{font-style:normal;color:__BRONZE__;margin-left:12px;font-weight:500}
.tag{display:inline-block;border:2px solid __BRONZE__;border-radius:999px;padding:8px 22px;
font-size:22px;font-weight:600;letter-spacing:.04em}
#cap{position:absolute;left:50%;bottom:52px;transform:translateX(-50%);max-width:1540px;
background:rgba(6,64,43,.93);border-radius:10px;padding:14px 34px;text-align:center;
font-size:38px;line-height:1.35;font-weight:500;color:__TEXT__;white-space:normal;z-index:50}
#cap b{color:__BRONZE__;font-weight:700}
#curtain{position:absolute;inset:0;background:__CANVAS__;z-index:60}
"""


def css() -> str:
    out = CSS
    for k, v in {"__FONTS__": GOOGLE_FONTS_URL, "__CANVAS__": DARK["canvas"],
                 "__BODY__": FONT_BODY, "__DISPLAY__": FONT_DISPLAY, "__TEXT__": DARK["text"],
                 "__MUTED__": DARK["muted"], "__IVORY__": P["ivory-2"],
                 "__INK__": P["graphite"], "__BRONZE__": P["mineral-bronze"]}.items():
        out = out.replace(k, v)
    return out

ENGINE = """
const B = window.BEATS, DUR = window.DUR;
const T = s => { if (typeof s === 'number') return s;
  if (/^[+-]?[0-9.]+$/.test(s)) return parseFloat(s);
  const m = String(s).match(/^([a-z0-9_]*)([+-][0-9.]+)?$/i);
  return (m[1] ? B[m[1]] : 0) + (m[2] ? parseFloat(m[2]) : 0); };
const cl = x => Math.max(0, Math.min(1, x));
const ease = x => 1 - Math.pow(1 - cl(x), 3);
const io = x => { x = cl(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const FX = {
  fade: (e, p) => { e.style.opacity = p; },
  rise: (e, p) => { e.style.opacity = p; e.style.transform = `translateY(${(1 - p) * 46}px)`; },
  pop: (e, p) => { e.style.opacity = p; e.style.transform = `scale(${.82 + .18 * p})`; },
  left: (e, p) => { e.style.opacity = p; e.style.transform = `translateX(${(p - 1) * 60}px)`; },
  growx: (e, p) => { e.style.transform = `scaleX(${p})`; },
  growy: (e, p) => { e.style.transform = `scaleY(${p})`; },
  wipe: (e, p) => { e.style.clipPath = `inset(-20px ${(1 - p) * 100}% -20px -20px)`; },
  draw: (e, p) => { e.style.strokeDashoffset = 1 - p; },
  box: (e, p) => { e.style.opacity = p; e.style.transform = `scale(${1.12 - .12 * p})`; },
};
const fmt = (v, dec, sep) => { const s = v.toFixed(dec);
  if (!sep) return s; const [i, f] = s.split('.');
  return i.replace(/\\B(?=(\\d{3})+(?!\\d))/g, ',') + (f ? '.' + f : ''); };
window.seek = t => {
  // a 1 px corner dot alternates by one color level each frame, so every capture has damage
  // (Chromium waits for a new frame before answering a screenshot of an unchanged page)
  document.getElementById('tick').style.background =
    Math.round(t * 30) % 2 ? 'rgb(6,64,43)' : 'rgb(6,64,44)';
  for (const e of document.querySelectorAll('[data-in]')) {
    const t0 = T(e.dataset.in), d = parseFloat(e.dataset.d || '.75');
    let p = ease((t - t0) / d);
    if (e.dataset.out) p = Math.min(p, 1 - ease((t - T(e.dataset.out)) / .45));
    FX[e.dataset.fx || 'rise'](e, p);
    if (e.dataset.count) {
      const v = parseFloat(e.dataset.count) * ease((t - t0) / 1.2);
      e.textContent = (e.dataset.pre || '') + fmt(v, parseInt(e.dataset.dec || '0'),
        e.dataset.sep) + (e.dataset.suf || '');
    }
  }
  for (const c of document.querySelectorAll('.cam')) {
    const keys = JSON.parse(c.dataset.keys);
    let [, x, y, s, ax, ay] = keys[0];
    for (const k of keys.slice(1)) {
      const p = io((t - T(k[0])) / (k[6] || 1.1));
      x += (k[1] - x) * p; y += (k[2] - y) * p; s += (k[3] - s) * p;
      ax += (k[4] - ax) * p; ay += (k[5] - ay) * p;
    }
    c.style.transform = `translate(${ax - x * s}px, ${ay - y * s}px) scale(${s})`;
  }
  const cap = document.getElementById('cap');
  const cue = window.CUES.find(c => t >= c[0] && t < c[1]);
  if (cue) { if (cap.dataset.k !== String(cue[0])) { cap.innerHTML = cue[2];
    cap.dataset.k = String(cue[0]); } cap.style.opacity = 1; } else cap.style.opacity = 0;
  const cur = document.getElementById('curtain');
  let o = 1 - ease(t / .35);
  if (window.FADE_OUT) o = Math.max(o, ease((t - (DUR - .6)) / .6));
  cur.style.opacity = o;
};
"""


# ------------------------------------------------------------------ small builders
def a(at: str, fx: str = "rise", d: float | None = None, out: str | None = None) -> str:
    s = f' data-in="{at}" data-fx="{fx}"'
    if d:
        s += f' data-d="{d}"'
    if out:
        s += f' data-out="{out}"'
    return s


def box(b, at, out=None, pad=10, ring=False) -> str:
    x, y, w, h = b
    cls = "hl ring" if ring else "hl"
    return (f'<div class="{cls}" style="left:{x - pad}px;top:{y - pad}px;width:{w + 2 * pad}px;'
            f'height:{h + 2 * pad}px"{a(at, "box", 0.6, out)}></div>')


def shot(img: Path, w: int, h: int, keys: list, inner: str, at: str, out: str | None,
         paper: bool = False, bg: str = "dark") -> str:
    cls = "paper" if paper else ""
    return (f'<div class="layer {bg}"{a(at, "fade", 0.5, out)}>'
            f'<div class="cam" data-keys=\'{json.dumps(keys)}\' style="width:{w}px;height:{h}px">'
            f'<img class="{cls}" src="{img.as_uri()}" style="width:{w}px;height:{h}px">'
            f"{inner}</div></div>")


def callout(big: str, label: str, x: int, y: int, at: str, out: str | None = None,
            w: int = 560, count: dict | None = None) -> str:
    attrs = ""
    if count:
        attrs = "".join(f' data-{k}="{v}"' for k, v in count.items())
    big_html = f'<div class="big"{attrs}>{big}</div>'
    return (f'<div class="callout" style="left:{x}px;top:{y}px;width:{w}px"'
            f'{a(at, "pop", 0.6, out)}>{big_html}<div class="lab">{label}</div></div>')


def chip(name: str, at: str = "0") -> str:
    return f'<div class="chip"{a(at, "fade", 0.5)}>{name}<i>synthetic data</i></div>'


def highlight_numbers(text: str) -> str:
    t = html.escape(text, quote=False)
    return re.sub(r"(R\$ ?)?[+−-]?\d[\d,.]*(%| p\.p\.| points| million)?",
                  lambda m: f"<b>{m.group(0)}</b>", t)


# ------------------------------------------------------------------ scene bodies
def s_open(shots) -> str:
    bars = [73.0, 64.8, 92.8, 66.1, 60.5, 64.5, 71.8]  # M01 by acquirer, P1 dashboard
    p1 = "".join(
        f'<rect x="{12 + i * 34}" y="{150 - v * 1.5}" width="24" height="{v * 1.5}" '
        f'fill="{P["deep-forest"]}" style="transform-origin:0 150px"{a(f"q1+{0.3 + i * .06}", "growy", .6)}/>'
        for i, v in enumerate(bars))
    tpv = [("Actual", 28.14, SERIES["actual"]), ("Budget v1", 18.40, SERIES["plan"]),
           ("Forecast", 22.39, SERIES["forecast"])]  # P2 one-pager, R$ M
    p2 = "".join(
        f'<rect x="{20 + i * 82}" y="{150 - v * 4.6}" width="56" height="{v * 4.6}" fill="{c}" '
        f'style="transform-origin:0 150px"{a(f"q2+{0.3 + i * .1}", "growy", .6)}/>'
        f'<text x="{48 + i * 82}" y="{142 - v * 4.6}" text-anchor="middle" font-size="15" '
        f'fill="{P["graphite"]}">{v:.1f}</text>'
        for i, (_, v, c) in enumerate(tpv))
    sx = lambda v: 20 + v * 52  # noqa: E731  0..4 p.p.
    p3 = (f'<line x1="{sx(0)}" y1="40" x2="{sx(0)}" y2="130" stroke="{P["border-strong"]}" '
          f'stroke-dasharray="5 5"/><line x1="{sx(1.91)}" y1="85" x2="{sx(3.57)}" y2="85" '
          f'stroke="{P["deep-forest"]}" stroke-width="4" pathLength="1" stroke-dasharray="1" '
          f'{a("q3+0.4", "draw", .8)}/><circle cx="{sx(2.74)}" cy="85" r="9" '
          f'fill="{P["bronze-text"]}"{a("q3+0.9", "pop", .4)}/>'
          f'<text x="{sx(2.74)}" y="66" text-anchor="middle" font-size="16" '
          f'fill="{P["graphite"]}"{a("q3+1.0", "fade")}>+2.74</text>'
          + "".join(f'<text x="{sx(v)}" y="150" text-anchor="middle" font-size="13" '
                    f'fill="{P["text-muted"]}">{v}</text>' for v in range(5)))
    cards = [
        ("q1", "Payment Intelligence", "Where do payments fail?",
         "Attempt authorization rate by acquirer", p1),
        ("q2", "TPV and Revenue Forecasting", "Where will the quarter close?",
         "TPV T4 2025, R$ million", p2),
        ("q3", "A/B Testing Lab", "Is a checkout change safe to launch?",
         "Conversion lift B − A, 95% CI (p.p.)", p3),
    ]
    html_cards = "".join(
        f'<div class="abs" style="left:{872 + i * 336}px;top:250px;width:312px;height:520px;'
        f'background:{P["ivory-2"]};color:{P["graphite"]};border-radius:14px;padding:30px 26px;'
        f'display:flex;flex-direction:column"{a(beat, "rise", .8)}>'
        f'<div style="font-size:21px;font-weight:600;color:{P["bronze-text"]}">{name}</div>'
        f'<div class="serif" style="font-size:38px;line-height:1.12;margin-top:16px;'
        f'color:{P["deep-forest"]}">{q}</div><div style="flex:1"></div>'
        f'<svg width="260" height="160" viewBox="0 0 260 160" style="overflow:visible">{svg}</svg>'
        f'<div style="font-size:17px;color:{P["text-muted"]};margin-top:14px;line-height:1.3">'
        f"{cap}</div></div>"
        for i, (beat, name, q, cap, svg) in enumerate(cards))
    return f"""<div class="layer dark">
<div class="abs" style="left:150px;top:250px;width:640px">
 <div style="display:flex;align-items:center;gap:18px;margin-bottom:64px"{a("0", "fade", .6)}>
  <img src="{LOGO_REV}" style="width:70px;height:70px">
  <div style="font-size:24px;line-height:1.3;color:{DARK["muted"]}"><b class="serif"
   style="display:block;font-size:30px;color:{DARK["text"]}">Stephany Alves</b>
   Signal &amp; Structure</div></div>
 <h1 class="serif" style="font-size:112px;line-height:1.02"{a("0.15", "rise", .9)}>Fintech
  Analytics Lab</h1>
 <div style="width:88px;height:4px;background:{P["mineral-bronze"]};margin:40px 0;
  transform-origin:0 0"{a("intro", "growx", .7)}></div>
 <p style="font-size:34px;line-height:1.35;color:{DARK["muted"]}"{a("intro+0.2")}>Three
  recurring decisions, one app each.</p>
 <div style="display:flex;gap:14px;margin-top:44px">
  <span class="tag"{a("code", "pop", .5)}>REPRODUCIBLE CODE</span>
  <span class="tag" style="background:{P["mineral-bronze"]};color:{P["deep-forest"]}"
   {a("synth", "pop", .5)}>SYNTHETIC DATA</span></div>
</div>{html_cards}</div>"""


def s_method() -> str:
    steps = [
        ("stack", "Local stack", "Python 3.12, SQL and DuckDB on one machine, free tools only",
         "import duckdb, pandas"),
        ("seeds", "Fixed seeds", "Deterministic generators: the same seed rebuilds the same data",
         "seed = 20261121"),
        ("tests", "Tested pipelines", "pytest, Ruff and CI run on every change",
         "pytest -q && ruff check"),
        ("denom", "Explicit denominators", "Each metric states its grain and its denominator",
         "M02 = approved ÷ 447,090 payments"),
    ]
    cols = "".join(
        f'<div class="abs" style="left:{130 + i * 430}px;top:390px;width:400px"{a(b, "rise", .8)}>'
        f'<div style="width:84px;height:84px;border-radius:50%;border:3px solid '
        f'{P["mineral-bronze"]};display:flex;align-items:center;justify-content:center;'
        f'font-size:38px;font-weight:600;background:{DARK["canvas"]}">{i + 1}</div>'
        f'<div class="serif" style="font-size:58px;margin-top:34px">{t}</div>'
        f'<div style="font-size:33px;line-height:1.35;color:{DARK["muted"]};margin-top:14px">'
        f'{d}</div><div style="margin-top:26px;font-family:\'IBM Plex Mono\',monospace;'
        f'font-size:26px;color:{P["mineral-bronze"]};border-left:3px solid {P["mineral-bronze"]};'
        f'padding-left:14px">{code}</div></div>'
        for i, (b, t, d, code) in enumerate(steps))
    line = "".join(
        f'<div class="abs" style="left:{172 + i * 430}px;top:431px;width:430px;height:3px;'
        f'background:{DARK["border"]};transform-origin:0 0"{a(f"{steps[i + 1][0]}-0.1", "growx", .6)}></div>'
        for i in range(3))
    return f"""<div class="layer dark">
<h2 class="serif abs" style="left:150px;top:170px;font-size:84px"{a("0", "rise", .8)}>How the lab
 is built</h2>
<div class="abs" style="left:150px;top:300px;font-size:30px;color:{DARK["muted"]}"
 {a("local", "fade")}>Everything runs locally and rebuilds from scratch.</div>
{line}{cols}</div>"""


def s_p1(sh) -> str:
    ov, er = sh["p1_overview"], sh["p1_errors"]
    kpi, att = ov["boxes"]["kpi_success"], ov["boxes"]["kpi_attempts"]
    br, peak = er["boxes"]["panels"][0], er["boxes"]["peaks"][0]
    k_ov = [["0", 960, 540, 1, 960, 540],
            ["attempts", att[0] + 220, att[1] + 10, 1.55, 760, 470],
            ["success", kpi[0] + kpi[2] / 2, kpi[1] + kpi[3] / 2, 2.3, 660, 450]]
    k_er = [["acq", br[0] + br[2] / 2, br[1] + br[3] / 2, 1.15, 960, 540],
            ["acq+0.5", br[0] + br[2] / 2, br[1] + br[3] / 2 - 20, 2.0, 680, 500]]
    reroute = [("ACQ_BR_B", 321, -2901, -345, -1606, "negative"),
               ("ACQ_CL_B", 188, -626, -79, -350, "negative"),
               ("ACQ_MX_A", 255, -1725, 895, -451, "uncertain")]  # diagnostic memo, S1, θ = 1
    zx = lambda v: 1180 + (v + 3000) / 4500 * 560  # noqa: E731  R$ -3000..+1500
    rows = ""
    for i, (acq, dp, lo, hi, est, verdict) in enumerate(reroute):
        y = 420 + i * 130
        rows += (
            f'<div class="abs" style="left:150px;top:{y}px;font-size:30px;font-weight:600">{acq}'
            f"</div>"
            f'<div class="abs" style="left:420px;top:{y - 6}px;height:46px;width:{dp * 1.3}px;'
            f'background:{P["deep-forest"]};transform-origin:0 0"'
            f'{a(f"reroute+{0.2 + i * .25}", "growx", .7)}></div>'
            f'<div class="abs" style="left:{432 + dp * 1.3}px;top:{y - 2}px;font-size:30px;'
            f'font-weight:600"{a(f"reroute+{0.6 + i * .25}", "fade")}>+{dp}</div>'
            f'<div class="abs" style="left:{zx(lo)}px;top:{y + 17}px;height:5px;'
            f'width:{zx(hi) - zx(lo)}px;background:{P["bronze-text"] if hi < 0 else P["graphite"]};'
            f'transform-origin:0 0"{a(f"margin+{0.2 + i * .3}", "growx", .7)}></div>'
            f'<div class="abs" style="left:{zx(est) - 11}px;top:{y + 8}px;width:22px;height:22px;'
            f'border-radius:50%;background:{P["bronze-text"] if hi < 0 else P["graphite"]}"'
            f'{a(f"margin+{0.6 + i * .3}", "pop", .4)}></div>'
            f'<div class="abs" style="left:1790px;top:{y}px;font-size:26px;font-weight:600;'
            f'color:{P["bronze-text"] if hi < 0 else P["graphite"]}"'
            f'{a(f"margin+{0.8 + i * .3}", "left", .5)}>{verdict}</div>')
    axis = (f'<div class="abs" style="left:{zx(0)}px;top:380px;width:2px;height:400px;'
            f'background:{P["border-strong"]}"{a("margin", "fade")}></div>'
            + "".join(f'<div class="abs" style="left:{zx(v) - 60}px;top:800px;width:120px;'
                      f'text-align:center;font-size:20px;color:{P["text-muted"]}"'
                      f'{a("margin", "fade")}>{v:+,}</div>' for v in (-3000, -1500, 0, 1500)))
    chart = f"""<div class="layer light"{a("reroute", "fade", .5)}>
<div class="serif abs" style="left:150px;top:120px;font-size:60px;color:{P["deep-forest"]}">
 Rerouting soft-decline retries to the other acquirer</div>
<div class="abs" style="left:150px;top:210px;font-size:24px;color:{P["text-muted"]}">Scenario S1,
 θ = 1, the 3 of 6 directions that approve more. Synthetic data; source: P1 diagnostic memo.</div>
<div class="abs" style="left:150px;top:320px;font-size:24px;font-weight:600;
 color:{P["text-muted"]}">Δ approved payments</div>
<div class="abs" style="left:1180px;top:320px;font-size:24px;font-weight:600;
 color:{P["text-muted"]}"{a("margin", "fade")}>Δ contribution, 95% bootstrap CI (R$)</div>
{axis}{rows}</div>"""
    return (
        shot(Path(ov["img"]), 1920, 1080, k_ov,
             box(att, "attempts", "success", 8) + box(kpi, "success+0.3", "acq", 12),
             "0", "acq")
        + callout("500,000", "payment attempts in 2025, <b>synthetic</b>", 1190, 560,
                  "attempts+0.2", "success", count={"count": 500000, "sep": 1})
        + callout("80.6%", "payment success (M02)<br><b>denominator: 447,090 payments</b>",
                  1190, 520, "success+0.5", "acq", count={"count": 80.6, "dec": 1, "suf": "%"})
        + shot(Path(er["img"]), 1920, 1080, k_er, box(br, "acq+0.8", "reroute", 8, ring=True)
               + box(peak, "peak", "reroute", 4), "acq", "reroute")
        + callout("2.44×", "ACQ_BR_B technical errors<br><b>2.5% off-peak → 6.1% at 19–22h</b>",
                  1250, 300, "peak+0.3", "reroute", w=560)
        + chart + chip("Payment Intelligence"))


def s_p2(sh) -> str:
    cl, op = sh["p2_closing"], sh["onepager"]
    kpi = cl["boxes"]["kpi_tpv"]
    opk, bars = op["boxes"]["kpi_tpv"], op["boxes"]["bars"]
    ow, oh = op["size"]
    row = lambda i: [bars[0] - 4, bars[1] + i * 30 - 2, 500, 26]  # noqa: E731  one-pager bar rows
    k_cl = [["0", 960, 540, 1, 960, 540],
            ["actual+0.2", kpi[0] + kpi[2] / 2, kpi[1] + kpi[3] / 2, 2.3, 680, 440]]
    bx, by = bars[0] + bars[2] / 2, bars[1] + bars[3] / 2
    k_op = [["budget", ow / 2, 420, 1.15, 960, 520],
            ["budget+0.3", bx + 40, by, 2.0, 720, 470],
            ["onepager", ow / 2, 320, 1.3, 960, 500]]
    # timeline: Jan 1 .. Dec 31 2025 mapped to x 200..1720
    tx = lambda m: 200 + m / 12 * 1520  # noqa: E731
    champs = [("TPV", "SARIMA"), ("Net revenue", "SARIMA"), ("Contribution", "MA7")]
    timeline = f"""<div class="layer dark"{a("0", "fade", .4, "actual")}>
<div class="serif abs" style="left:200px;top:160px;font-size:72px">Forecasting cockpit, 2025</div>
<div class="abs" style="left:200px;top:470px;width:1520px;height:4px;background:{DARK["border"]}">
</div>
<div class="abs" style="left:{tx(0)}px;top:440px;width:{tx(9) - tx(0)}px;height:64px;
 background:{P["muted-sage"]};border-radius:8px;transform-origin:0 0"{a("froze", "growx", 1.0)}>
</div>
<div class="abs" style="left:{tx(0) + 24}px;top:456px;font-size:26px;font-weight:600;
 color:{P["deep-forest"]}"{a("froze+0.6", "fade")}>Training and 26 rolling-origin backtests</div>
<div class="abs" style="left:{tx(9) - 2}px;top:380px;width:4px;height:190px;
 background:{P["mineral-bronze"]}"{a("froze+0.9", "growy", .5)}></div>
<div class="abs" style="left:{tx(9) - 220}px;top:322px;width:440px;text-align:center;
 font-size:26px;font-weight:600"{a("froze+1.0", "pop", .5)}>Cut-off 2025-09-30</div>
<div class="abs" style="left:{tx(9) + 4}px;top:440px;width:{tx(12) - tx(9) - 4}px;height:64px;
 border:3px solid {P["mineral-bronze"]};border-radius:8px"{a("holdout", "pop", .6)}></div>
<div class="abs" style="left:{tx(9) + 24}px;top:456px;font-size:26px;font-weight:600"
 {a("holdout+0.2", "fade")}>Holdout T4</div>
<div class="abs" style="left:{tx(9) + 4}px;top:586px;width:400px;font-size:24px;
 color:{DARK["muted"]}"{a("holdout+0.4", "fade")}>scored once, after the freeze</div>
<div class="abs" style="left:200px;top:640px;font-size:26px;color:{DARK["muted"]}"
 {a("froze+1.3", "fade")}>Frozen champions</div>
{"".join(f'<div class="abs" style="left:{200 + i * 330}px;top:690px;border:2px solid '
         f'{DARK["border"]};border-radius:10px;padding:14px 22px;font-size:26px"'
         f'{a(f"froze+{1.4 + i * .2}", "rise", .5)}>{n} <b style="color:{P["mineral-bronze"]}">'
         f'{m}</b></div>' for i, (n, m) in enumerate(champs))}
<div class="abs" style="left:{tx(0)}px;top:520px;font-size:22px;color:{DARK["muted"]}">Jan</div>
<div class="abs" style="left:{tx(12) - 40}px;top:520px;font-size:22px;color:{DARK["muted"]}">
 Dec</div></div>"""
    op_inner = (box(row(1), "budget+0.5", "onepager", 6) + box(row(3), "fcst", "onepager", 6)
                + box(row(1), "onepager+0.2", None, 6, ring=True)
                + box(row(3), "onepager+0.2", None, 6, ring=True)
                + box(opk, "onepager+0.3", None, 8, ring=True))
    return (
        timeline
        + shot(Path(cl["img"]), 1920, 1080, k_cl, box(kpi, "actual+0.6", None, 12), "actual",
               "budget")
        + callout("R$ 28.1M", "actual TPV, closing quarter T4<br><b>28,142,909</b>",
                  1200, 520, "actual+0.8", "budget", w=600,
                  count={"count": 28.1, "dec": 1, "pre": "R$ ", "suf": "M"})
        + shot(Path(op["img"]), ow, oh, k_op, op_inner, "budget", None, paper=True)
        + callout("−34.6%", "budget v1 vs actual TPV<br><b>R$ 18.40M vs R$ 28.14M</b>",
                  1250, 250, "budget+0.7", "onepager", w=560)
        + callout("−20.4%", "forecast vs actual TPV<br><b>R$ 22.39M vs R$ 28.14M</b>",
                  1250, 560, "fcst+0.2", "onepager", w=560)
        + f'<div class="callout" style="left:1290px;top:640px;width:520px;padding:22px 30px"'
          f'{a("onepager+0.4", "pop", .5)}><div class="lab" style="margin:0;color:'
          f'{DARK["text"]}">Executive one-pager, generated from the computed tables</div></div>'
        + chip("TPV and Revenue Forecasting"))


def s_p3(sh) -> str:
    ov, rs, gd, sr = sh["p3_overview"], sh["p3_results"], sh["p3_guardrails"], sh["p3_srm"]
    lock = ov["boxes"]["lock"]
    k_ov = [["0", 960, 540, 1, 960, 540],
            ["lock+0.3", lock[0] + 560, lock[1], 1.45, 960, 420]]
    kd, ci = rs["boxes"]["kpi_diff"], rs["boxes"]["ci"]
    k_rs = [["launch+1.4", 960, 540, 1, 960, 540],
            ["launch+1.6", kd[0] + kd[2] / 2, kd[1] + kd[3] / 2, 2.2, 640, 400],
            ["launch+3.6", ci[0] + ci[2] / 2, ci[1] + ci[3] / 2, 1.45, 960, 470]]
    tb = gd["boxes"]["table"]
    k_gd = [["guard", 960, 540, 1, 960, 540],
            ["guard+0.15", tb[0] + tb[2] / 2, tb[1] + tb[3] / 2, 1.5, 960, 440, 0.8]]
    bn, vd = sr["boxes"]["banner"], sr["boxes"]["verdict"]
    k_sr = [["srm", 960, 540, 1, 960, 540],
            ["srm+0.2", bn[0] + bn[2] / 2, bn[1] + 50, 1.9, 760, 400]]
    scen = [("null", "−0.31 p.p.", "INCONCLUSIVE", False),
            ("positive", "+2.74 p.p.", "LAUNCH", True),
            ("negative", "−3.33 p.p.", "DO NOT LAUNCH", False),
            ("srm", "+2.89 p.p.", "INVALID", False),
            ("missing", "−3.44 p.p.", "INVALID", False)]  # experiment_report.md
    cards = "".join(
        f'<div class="abs" style="left:{150 + i * 330}px;top:380px;width:300px;height:300px;'
        f'border-radius:14px;padding:28px;background:{P["ivory-2"] if hot else "transparent"};'
        f'color:{P["deep-forest"] if hot else DARK["text"]};border:2px solid '
        f'{P["mineral-bronze"] if hot else DARK["border"]}"{a(f"five+{0.1 + i * .22}", "rise", .6)}>'
        f'<div style="font-size:26px;font-weight:600">{n}</div>'
        f'<div class="serif" style="font-size:50px;margin-top:40px">{d}</div>'
        f'<div style="font-size:18px;opacity:.8;margin-top:6px">conversion, B − A</div>'
        f'<div style="position:absolute;left:28px;bottom:28px;font-size:24px;font-weight:700;'
        f'color:{P["bronze-text"] if hot else P["mineral-bronze"]}">{dec}</div></div>'
        for i, (n, d, dec, hot) in enumerate(scen))
    scenes = f"""<div class="layer dark"{a("five", "fade", .4, "launch+1.4")}>
<div class="serif abs" style="left:150px;top:180px;font-size:72px">Five synthetic scenarios,
 one locked decision rule</div>{cards}
<div class="abs" style="left:470px;top:370px;width:320px;height:320px;border:4px solid {P["mineral-bronze"]};
border-radius:18px"{a("launch", "box", .6)}></div></div>"""
    return (
        shot(Path(ov["img"]), 1920, 1080, k_ov, box(lock, "lock+0.6", None, 8), "0", "five")
        + "<!-- scenarios stay until launch+1.4 so the LAUNCH card is on screen when it is said -->"
        + callout("v1.0.0", "protocol locked before analysis<br><b>SHA-256 verified at load</b>",
                  1190, 620, "before", "five", w=600)
        + scenes
        + shot(Path(rs["img"]), 1920, 1080, k_rs,
               box(kd, "launch+2.0", "launch+3.6", 10) + box(ci, "launch+3.9", None, 8, ring=True),
               "launch+1.4", "guard")
        + callout("+2.74 p.p.", "conversion lift, B − A<br><b>95% CI +1.91 to +3.57 p.p.</b>",
                  1150, 560, "launch+2.2", "guard", w=640)
        + shot(Path(gd["img"]), 1920, 1080, k_gd, box(tb, "guard+0.4", None, 6), "guard", "srm")
        + callout("5 of 5", "guardrails pass<br><b>chargebacks, failures, latency, cost, "
                  "abandonment</b>", 1250, 120, "guard+0.5", "srm", w=600)
        + shot(Path(sr["img"]), 1920, 1080, k_sr, box(bn, "srm+0.5", None, 8)
               + box(vd, "srm+0.8", None, 8, ring=True), "srm", None)
        + callout("INVALID", "sample ratio mismatch<br><b>SRM p = 6.84e-27, no effect read</b>",
                  1200, 600, "srm+1.0", None, w=600)
        + chip("A/B Testing Lab"))


def s_end() -> str:
    return f"""<div class="layer dark" style="display:flex;flex-direction:column;
align-items:center;justify-content:center;text-align:center;padding-bottom:120px">
<img src="{LOGO_REV}" style="width:150px;height:150px;margin-bottom:50px"{a("0", "pop", .9)}>
<div class="serif" style="font-size:100px"{a("title", "rise", .8)}>Fintech Analytics Lab</div>
<div style="font-size:40px;color:{DARK["muted"]};margin-top:26px"{a("motto", "rise")}>Synthetic
 data, real methods.</div>
<div style="width:88px;height:4px;background:{P["mineral-bronze"]};margin:52px 0 40px;
 transform-origin:50% 0"{a("motto+0.4", "growx", .6)}></div>
<div class="serif" style="font-size:44px"{a("motto+0.6")}>Stephany Alves</div>
<div style="font-size:30px;color:{DARK["muted"]};margin-top:10px"{a("sign", "fade", .6)}>Signal
 &amp; Structure</div>
<div style="font-size:26px;color:{DARK["muted"]};margin-top:34px"{a("motto+0.9")}>
 github.com/stephanyalves-eng/fintech-analytics-lab</div></div>"""


def page(i: int, beats: dict, cues: list, dur: float, shots: dict, fade_out: bool) -> str:
    body = [lambda: s_open(shots), s_method, lambda: s_p1(shots), lambda: s_p2(shots),
            lambda: s_p3(shots), s_end][i]()
    data = (f"window.BEATS={json.dumps(beats)};window.DUR={dur:.4f};"
            f"window.FADE_OUT={str(fade_out).lower()};"
            f"window.CUES={json.dumps([[a_, b_, highlight_numbers(t)] for a_, b_, t in cues])};")
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{css()}</style></head>'
            f'<body>{body}<div id="cap"></div><div id="curtain"></div><div id="tick" style="position:absolute;left:0;top:0;width:1px;height:1px;z-index:70"></div>'
            f"<script>{data}{ENGINE}</script></body></html>")
