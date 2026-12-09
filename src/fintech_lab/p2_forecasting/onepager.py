"""Executive one-pager (self-contained A4 HTML, print-ready) generated from computed values only.

Layout follows the brief template of the procurement-market-briefs repository (SA Design System
2.0): dark header with the C2 symbol, KPI strip, numbered sections with a bronze rule, cards and
tables in IBM Plex Mono labels, and the brand footer with the source notes. Colors and fonts come
from the design tokens (fintech_lab.shared.brand); every number comes from the closing tables.
"""

from __future__ import annotations

import html
import re
from typing import Any

import pandas as pd

from fintech_lab.shared.brand import (
    ASSETS,
    DARK,
    FONT_BODY,
    FONT_DISPLAY,
    FONT_MONO,
    GOOGLE_FONTS_URL,
    PALETTE,
    SERIES,
    C,
)

SEVERITY_CLASS = {"red": "bad", "amber": "warn", "ok": "good"}


def _symbol(name: str) -> str:
    """Original C2 SVG inlined unchanged (no recolor, crop or redraw); size comes from the CSS."""
    s = (ASSETS / name).read_text(encoding="utf-8")
    return re.sub(r'\s(width|height)="\d+"', "", s[s.find("<svg"):], count=2)


def _css() -> str:
    t = {
        "page": C["bg"], "card": C["surface"], "sunken": C["quiet"], "ink": C["text"],
        "ink2": C["muted"], "forest": C["primary"], "forest500": C["border"],
        "sage300": DARK["muted"], "signal": C["highlight"], "signal700": C["accent"],
        "good": C["positive"], "warn": C["warning"], "bad": C["negative"],
        "warm": PALETTE["warm-ivory"], "sage500": PALETTE["muted-sage"],
        "body": FONT_BODY, "display": FONT_DISPLAY, "mono": FONT_MONO,
    }
    return """
@import url('%(fonts)s');
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; background: %(page)s; }
body { font-family: %(body)s; color: %(ink)s; font-feature-settings: 'tnum' 1; font-size: 8pt; }
.page { width: 210mm; height: 297mm; margin: 0 auto; padding: 9mm 11mm 7mm; display: flex;
  flex-direction: column; gap: 3.2mm; background: %(page)s; }
.page > * { flex-shrink: 0; }
.sym { display: inline-block; flex: none; line-height: 0; }
.sym svg { width: 100%%; height: 100%%; display: block; }
.hdr { background: %(forest)s; color: %(page)s; border-radius: 2mm; padding: 5mm 6mm 5.5mm;
  display: flex; gap: 4.5mm; align-items: flex-start; }
.hdr .hsym { width: 11mm; height: 11mm; margin-top: .4mm; }
.hdr .in { flex: 1; min-width: 0; display: flex; justify-content: space-between; gap: 6mm; }
.eyebrow { font-family: %(mono)s; font-weight: 500; font-size: 7pt; letter-spacing: .08em;
  text-transform: uppercase; color: %(sage300)s; display: flex; align-items: center; gap: 2mm; }
.eyebrow .node { width: 1.6mm; height: 1.6mm; background: %(signal)s; display: inline-block; }
.hdr h1 { font-family: %(display)s; font-size: 16pt; line-height: 1.18; font-weight: 400;
  margin: 2mm 0 0; }
.hdr .side { text-align: right; flex: none; }
.hdr .side .sm { font-family: %(mono)s; font-size: 6.5pt; letter-spacing: .08em;
  text-transform: uppercase; color: %(sage300)s; }
.hdr .side .big { font-family: %(display)s; font-size: 13pt; margin-top: 1mm; }
.syn { display: inline-block; font-family: %(mono)s; font-weight: 500; font-size: 6pt;
  letter-spacing: .08em; text-transform: uppercase; color: %(warm)s; border: 1px solid %(sage500)s;
  padding: .4mm 1.4mm; border-radius: 1mm; margin-top: 2.5mm; }
.lead { font-size: 8.6pt; line-height: 1.45; color: %(ink2)s; margin: 0; }
.kpis { display: grid; grid-template-columns: repeat(4, 1fr); gap: 3mm; }
.kpi { background: %(card)s; border: 1px solid %(sunken)s; border-radius: 2mm; padding: 3mm 3.2mm; }
.kpi.inv { background: %(forest)s; border-color: %(forest)s; color: %(page)s; }
.kpi .lb { font-family: %(mono)s; font-size: 6.2pt; letter-spacing: .08em;
  text-transform: uppercase; color: %(ink2)s; }
.kpi.inv .lb, .kpi.inv .d { color: %(sage300)s; }
.kpi .v { font-size: 17pt; font-weight: 500; letter-spacing: -.02em; margin-top: 1.2mm;
  line-height: 1; }
.kpi .d { font-size: 7pt; margin-top: 1.4mm; line-height: 1.3; color: %(ink2)s; }
.bad { color: %(bad)s !important; } .good { color: %(good)s !important; }
.warn { color: %(warn)s !important; }
.card { background: %(card)s; border: 1px solid %(sunken)s; border-radius: 2mm;
  padding: 3mm 3.4mm; }
.card svg { width: 100%%; height: auto; display: block; }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 4mm; }
.sec { position: relative; border-top: 1px solid %(sunken)s; padding-top: 1.8mm; margin-bottom: 2mm;
  display: flex; align-items: baseline; gap: 3mm; }
.sec::before { content: ''; position: absolute; top: -1px; left: 0; width: 12mm; height: 2px;
  background: %(signal)s; }
.sec .no { font-family: %(mono)s; font-weight: 500; font-size: 6.5pt; letter-spacing: .08em;
  color: %(signal700)s; }
.sec h2 { margin: 0; font-family: %(display)s; font-size: 11pt; font-weight: 500; line-height: 1.2;
  color: %(forest)s; }
.sec .r { margin-left: auto; font-family: %(mono)s; font-size: 6.2pt; letter-spacing: .08em;
  text-transform: uppercase; color: %(ink2)s; }
.ct { font-size: 8pt; font-weight: 500; margin: 0 0 .6mm; }
.cs { font-size: 6.8pt; color: %(ink2)s; margin: 0 0 1.4mm; }
table.t { width: 100%%; border-collapse: collapse; font-size: 7.6pt; }
table.t th { font-family: %(mono)s; font-weight: 500; font-size: 6.2pt; letter-spacing: .08em;
  text-transform: uppercase; color: %(ink2)s; text-align: right; padding: .8mm 1.2mm 1mm;
  border-bottom: 1px solid %(forest500)s; background: %(sunken)s; }
table.t td { padding: 1mm 1.2mm; border-bottom: 1px solid %(sunken)s; text-align: right; }
table.t th:first-child, table.t td:first-child { text-align: left; }
.dot { display: inline-block; width: 1.8mm; height: 1.8mm; border-radius: 50%%;
  margin-left: 1.2mm; background: currentColor; vertical-align: middle; }
ul.pc { list-style: none; margin: 0; padding: 0; font-size: 7.6pt; line-height: 1.42; }
ul.pc li { display: flex; gap: 2mm; margin-bottom: 1.3mm; }
ul.pc i { flex: none; width: 1.6mm; height: 1.6mm; margin-top: 1.3mm; background: %(forest)s; }
ul.pc i.bad { background: %(bad)s; } ul.pc i.warn { background: %(warn)s; }
.foot { margin-top: auto; border-top: 1px solid %(sunken)s; padding-top: 2mm; display: flex;
  gap: 5mm; align-items: flex-start; }
.foot .brand { display: flex; align-items: center; gap: 2mm; flex: none; }
.foot .brand .sym { width: 18px; height: 18px; }
.foot .wm { font-family: %(display)s; font-size: 10.5pt; color: %(forest)s; }
.foot .ss { font-family: %(mono)s; font-weight: 500; font-size: 5.8pt; letter-spacing: .12em;
  color: %(ink2)s; border-left: 1px solid %(sunken)s; padding-left: 2mm; }
.foot .src { font-size: 6.2pt; color: %(ink2)s; line-height: 1.4; }
code { font-family: %(mono)s; font-size: .95em; }
@media screen { html { background: %(sunken)s; } .page { margin: 6mm auto; } }
""" % {**t, "fonts": GOOGLE_FONTS_URL}  # noqa: UP031  (CSS braces)


def _bars(rows: list[tuple[str, float, str]]) -> str:
    """Horizontal bars as inline SVG; labels carry the values, so color is not the only channel."""
    top = max(v for _, v, _ in rows) or 1.0
    w_all, h, gap, left, right = 330, 18, 9, 104, 46
    height = len(rows) * (h + gap) - gap
    out = [f'<svg role="img" aria-label="TPV, actual and plans" viewBox="0 0 {w_all} {height}">']
    for i, (name, v, color) in enumerate(rows):
        y = i * (h + gap)
        w = (w_all - left - right) * v / top
        out.append(
            f'<text x="0" y="{y + 12.5}" font-size="9" fill="{C["text"]}">'
            f"{html.escape(name)}</text>"
            f'<rect x="{left}" y="{y}" width="{w:.1f}" height="{h}" fill="{color}"/>'
            f'<text x="{left + w + 4:.1f}" y="{y + 12.5}" font-size="9" font-weight="500" '
            f'fill="{C["text"]}">{v / 1e6:.2f}M</text>')
    out.append("</svg>")
    return "".join(out)


def _monthly(m: pd.DataFrame, holdout_start: str) -> str:
    """Monthly TPV: actual as columns, budget v1 as a line; the holdout quarter is shaded."""
    w_all, h_all, left, bottom, top_pad = 680, 128, 34, 18, 16
    top = max(m["actual_tpv"].max(), m["budget_v1_tpv"].max()) / 1e6
    top = (int(top / 2) + 1) * 2  # axis to the next even million
    plot_w, plot_h = w_all - left, h_all - bottom - top_pad
    slot = plot_w / len(m)
    y = lambda v: top_pad + plot_h * (1 - v / top)  # noqa: E731  v in millions
    out = [f'<svg role="img" aria-label="Monthly TPV, actual vs budget v1" '
           f'viewBox="0 0 {w_all} {h_all}">']
    first_t4 = next((i for i, d in enumerate(m["month"]) if str(d) >= holdout_start), len(m))
    if first_t4 < len(m):
        x0 = left + first_t4 * slot
        # the shaded band starts above the plot so its label never sits on a bar
        out.append(f'<rect x="{x0:.1f}" y="0" width="{w_all - x0:.1f}" '
                   f'height="{plot_h + top_pad}" fill="{C["quiet"]}"/>'
                   f'<text x="{w_all - 4}" y="10" text-anchor="end" font-size="8" '
                   f'fill="{C["muted"]}">Holdout T4, scored once</text>')
    for k in range(0, top + 1, 2):
        out.append(f'<line x1="{left}" x2="{w_all}" y1="{y(k):.1f}" y2="{y(k):.1f}" '
                   f'stroke="{C["grid"]}" stroke-width="{1 if k else 1.2}"/>'
                   f'<text x="{left - 5}" y="{y(k) + 3:.1f}" text-anchor="end" font-size="8" '
                   f'fill="{C["muted"]}">{k}</text>')
    pts = []
    for i, r in enumerate(m.itertuples()):
        cx = left + (i + .5) * slot
        a = r.actual_tpv / 1e6
        out.append(f'<rect x="{cx - slot * .3:.1f}" y="{y(a):.1f}" width="{slot * .6:.1f}" '
                   f'height="{y(0) - y(a):.1f}" fill="{SERIES["actual"]}"/>'
                   f'<text x="{cx:.1f}" y="{h_all - 5}" text-anchor="middle" font-size="8" '
                   f'fill="{C["muted"]}">{pd.Timestamp(r.month):%b}</text>')
        pts.append(f"{cx:.1f},{y(r.budget_v1_tpv / 1e6):.1f}")
    out.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{SERIES["plan"]}" '
               f'stroke-width="2"/>')
    out.extend(f'<circle cx="{p.split(",")[0]}" cy="{p.split(",")[1]}" r="2.4" '
               f'fill="{SERIES["plan"]}"/>' for p in pts)
    out.append("</svg>")
    return "".join(out)


def _legend(items: list[tuple[str, str, str]]) -> str:
    """Legend chips: (label, color, 'bar' | 'line')."""
    chips = "".join(
        f'<span style="display:inline-flex;align-items:center;gap:1.2mm;margin-right:4mm">'
        f'<i style="display:inline-block;width:{"3mm" if kind == "bar" else "4mm"};'
        f'height:{"2.4mm" if kind == "bar" else ".6mm"};background:{color}"></i>{label}</span>'
        for label, color, kind in items)
    return f'<p class="cs" style="margin-top:1mm">{chips}</p>'


def _pct(x: float) -> str:
    return f"{x:+.1%}"


def build_onepager(o: dict[str, Any], meta: dict[str, Any]) -> str:
    h = o["headline"].set_index("metric")
    tpv, nrev, cm = h.loc["TPV"], h.loc["Net revenue"], h.loc["Contribution margin"]
    cmp_ = o["budget_cmp"]

    bars = [("Actual", float(tpv.actual), SERIES["actual"]),
            ("Budget v1", float(tpv.budget), SERIES["plan"]),
            ("Forecast (composed)", float(tpv.forecast_composed), SERIES["forecast"])]
    if cmp_ is not None:
        bars.insert(2, ("Budget v2 (30/09)", float(cmp_.iloc[0].budget_v2), SERIES["comparison"]))

    br = o["budget_to_actual"]
    br = br[br["kind"].isin(["fee", "cost"])].assign(a=lambda x: x["effect"].abs()).nlargest(
        5, "a")
    bridge = "".join(
        f'<tr><td>{html.escape(r.step)}</td><td class="{"bad" if r.effect < 0 else "good"}">'
        f"{r.effect:+,.0f}</td></tr>" for r in br.itertuples())

    al_all = o["alerts_ex_ante"]
    al = al_all[al_all["severity"].isin(["red", "amber"])]
    alerts = "".join(
        f'<tr><td>{html.escape(str(r.alert))}</td><td>{html.escape(str(r.scope))}</td>'
        f"<td>{r.value:+.1%}</td><td class=\"{SEVERITY_CLASS[r.severity]}\">{r.severity}"
        f'<span class="dot"></span></td></tr>' for r in al.itertuples())
    n_red = int((al_all["severity"] == "red").sum())
    n_amber = int((al_all["severity"] == "amber").sum())

    monthly = (o["monthly_summary"].groupby("month")[["actual_tpv", "budget_v1_tpv"]].sum()
               .reset_index().sort_values("month"))
    holdout_start = str(pd.Timestamp(meta["as_of"]) + pd.Timedelta(days=1))[:10]
    champs = ", ".join(f"{k}: {v['model']}" for k, v in o["champions"].items())
    top_effect = br.iloc[0]

    def side(x: float) -> str:
        return "above" if x >= 0 else "below"

    headline = (f"TPV closed {abs(tpv.actual_vs_budget_pct):.1%} {side(tpv.actual_vs_budget_pct)} "
                f"budget v1; contribution margin landed {abs(cm.actual_vs_budget_pct):.1%} "
                f"{side(cm.actual_vs_budget_pct)} it")
    notes = [
        ("", f"TPV reached {tpv.actual / 1e6:.2f}M: the composed forecast was "
             f"{abs(tpv.forecast_err_pct):.1%} {side(tpv.forecast_err_pct)} actual and budget v1 "
             f"{abs(tpv.budget_err_pct):.1%} {side(tpv.budget_err_pct)}."),
        ("bad" if cm.actual_vs_budget_pct < 0 else "", f"Contribution margin "
         f"{cm.actual / 1e6:.2f}M vs budget v1 {cm.budget / 1e6:.2f}M; largest effect: "
         f"{html.escape(top_effect.step).lower()} ({top_effect.effect:+,.0f})."),
        ("warn" if n_red + n_amber else "", f"{n_red} red and {n_amber} amber alerts were raised "
         f"at the {meta['as_of']} cut-off, before the quarter was observed."),
        ("", "Bridges are arithmetic differences, not causes; scenarios are business "
             "assumptions, not statistical intervals."),
    ]
    note_items = "".join(f'<li><i class="{c}"></i><span>{t}</span></li>' for c, t in notes)

    def kpi(label: str, r: pd.Series, inv: bool = False) -> str:
        cls = "" if inv or r.actual_vs_budget_pct >= 0 else " bad"
        return (f'<div class="kpi{" inv" if inv else ""}"><div class="lb">{label}</div>'
                f'<div class="v{cls}">{r.actual / 1e6:.2f}M</div>'
                f'<div class="d">BRL · vs budget v1 {_pct(r.actual_vs_budget_pct)} · '
                f'vs forecast {_pct(r.actual_vs_forecast_pct)}</div></div>')

    body = f"""
<div class="hdr"><span class="sym hsym" aria-hidden="true">
{_symbol("SA-C2-editorial-mono-reversed.svg")}</span><div class="in"><div>
<div class="eyebrow"><span class="node"></span>Closing-quarter report · TPV, revenue and margin ·
Fintech Analytics Lab P2</div>
<h1>{headline}</h1>
<span class="syn">SYNTHETIC DATA · PORTFOLIO CASE</span></div>
<div class="side"><div class="sm">Quarter</div><div class="big">T4/2025</div>
<div class="sm" style="margin-top:2mm">Data cut-off</div>
<div class="big" style="font-size:9pt">{meta["as_of"]}</div></div></div></div>
<p class="lead">Forecasts were frozen at the cut-off (champions: {html.escape(champs)}; backtest
{meta["backtest_version"]}, assumptions {meta["assumptions_version"]}) and scored once against
the 92-day holdout. Revenue and margin are estimates [TO VERIFY].</p>
<div class="kpis">
{kpi("TPV", tpv, inv=True)}{kpi("Net revenue", nrev)}{kpi("Contribution margin", cm)}
<div class="kpi"><div class="lb">Ex-ante alerts</div><div class="v{" bad" if n_red else ""}">
{n_red + n_amber}</div><div class="d">{n_red} red · {n_amber} amber · of {len(al_all)} checks
</div></div></div>
<div class="two">
<div><div class="sec"><span class="no">01</span><h2>TPV: actual vs plans</h2>
<span class="r">BRL · T4/2025</span></div>
<div class="card"><p class="ct">Quarter total, BRL million</p>
<p class="cs">Budget v1 as of 2024-12-31; forecast composed from the frozen champions</p>
{_bars(bars)}</div></div>
<div><div class="sec"><span class="no">02</span><h2>Largest effects, budget v1 to actual</h2>
<span class="r">Contribution</span></div>
<table class="t"><tr><th>Bridge step</th><th>Effect, BRL</th></tr>{bridge}</table></div>
</div>
<div><div class="sec"><span class="no">03</span><h2>Monthly TPV, actual vs budget v1</h2>
<span class="r">All countries · 2025</span></div>
<div class="card"><p class="ct">BRL million per month</p>{_monthly(monthly, holdout_start)}
{_legend([("Actual", SERIES["actual"], "bar"), ("Budget v1", SERIES["plan"], "line")])}</div></div>
<div class="two">
<div><div class="sec"><span class="no">04</span><h2>Ex-ante alerts at the cut-off</h2>
<span class="r">Amber and red</span></div>
<table class="t"><tr><th>Alert</th><th>Scope</th><th>Value</th><th>Severity</th></tr>{alerts}
</table></div>
<div><div class="sec"><span class="no">05</span><h2>Reading the quarter</h2>
<span class="r">From the tables</span></div>
<div class="card"><ul class="pc">{note_items}</ul></div></div>
</div>
<div class="foot"><div class="brand"><span class="sym">{_symbol("SA-C2-micro-light.svg")}</span>
<span class="wm">Stephany Alves</span><span class="ss">SIGNAL &amp; STRUCTURE</span></div>
<div class="src">Synthetic data, portfolio purposes only: derived from synthetic P1 payments (seed
{meta["p1_seed"]}) and synthetic refunds and chargebacks; not real payment data or real-world
performance. Budget v1 is labelled as of 2024-12-31 but anchored on January 2025 data. One quarter
of synthetic data is not evidence of model accuracy. Generated by <code>cli report</code> from
computed tables only.</div></div>"""
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">'
            f"<title>P2 executive one-pager · T4/2025</title><style>{_css()}</style></head>"
            f'<body><div class="page">{body}</div></body></html>')
