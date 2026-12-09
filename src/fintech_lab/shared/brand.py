"""SA Design System 2.0 for every visual: colors, fonts, theme flags, CSS and Plotly styling.

Single source: ``shared/design_tokens/sa_tokens.json``. No hex literal should live outside it.
"""

from __future__ import annotations

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
TOKENS_PATH = REPO_ROOT / "shared" / "design_tokens" / "sa_tokens.json"
SA = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
PALETTE: dict[str, str] = SA["color"]
_LIGHT = SA["role"]["light"]

# Semantic roles (light theme) under the short names the apps already use.
C: dict[str, str] = {
    "bg": PALETTE[_LIGHT["canvas"]],
    "surface": PALETTE[_LIGHT["surface"]],
    "text": PALETTE[_LIGHT["text"]],
    "muted": PALETTE[_LIGHT["muted"]],
    "border": PALETTE[_LIGHT["border"]],
    "primary": PALETTE[_LIGHT["action"]],
    "on_primary": PALETTE[_LIGHT["on-action"]],
    "accent": PALETTE[_LIGHT["accent"]],
    "positive": PALETTE[_LIGHT["success"]],
    "warning": PALETTE[_LIGHT["warning"]],
    "negative": PALETTE[_LIGHT["error"]],
    "info": PALETTE[_LIGHT["info"]],
    "grid": PALETTE[SA["chart"]["gridline"]],
    "axis": PALETTE[SA["chart"]["axis"]],
    "highlight": PALETTE[SA["chart"]["highlight"]],
    "quiet": PALETTE["stone"],
}
DARK: dict[str, str] = {k: PALETTE[v] for k, v in SA["role"]["dark"].items()}
ASSETS = REPO_ROOT / "shared" / "brand_assets"
FAVICON = str(ASSETS / "SA-C2-micro-light-64.png")
CATEGORICAL: list[str] = [PALETTE[k] for k in SA["chart"]["categorical"]]
# For > 5 fixed entities (e.g. 7 acquirers); Sage/Bronze only as large marks, always with labels.
CATEGORICAL_EXT: list[str] = [PALETTE[k] for k in SA["chart"]["categorical_extended"]]
SERIES: dict[str, str] = {k: PALETTE[v] for k, v in SA["chart"]["series"].items()}

FONT_BODY = SA["font"]["body"]
FONT_DISPLAY = SA["font"]["display"]
FONT_MONO = SA["font"]["mono"]
GOOGLE_FONTS_URL = SA["font"]["google_fonts"]


def rgba(hex_color: str, alpha: float) -> str:
    """``#RRGGBB`` + alpha -> ``rgba(r,g,b,a)`` (for translucent bands)."""
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{alpha})"


def streamlit_theme_args() -> list[str]:
    """``streamlit run`` flags that apply the SA light theme and fonts."""
    one = SA["font"]["google_fonts_single"]  # Streamlit accepts one family per font URL
    return [
        "--theme.base", "light",
        "--theme.primaryColor", C["primary"],
        "--theme.backgroundColor", C["bg"],
        "--theme.secondaryBackgroundColor", C["surface"],
        "--theme.textColor", C["text"],
        "--theme.borderColor", C["border"],
        "--theme.linkColor", C["primary"],
        "--theme.baseRadius", "4px",
        "--client.toolbarMode", "minimal",
        "--theme.sidebar.backgroundColor", DARK["canvas"],
        "--theme.sidebar.secondaryBackgroundColor", DARK["surface"],
        "--theme.sidebar.textColor", DARK["text"],
        "--theme.sidebar.primaryColor", DARK["action"],
        "--theme.sidebar.borderColor", DARK["border"],
        "--theme.font", f"IBM Plex Sans:{one['body']}",
        "--theme.headingFont", f"Newsreader:{one['display']}",
        "--theme.codeFont", f"IBM Plex Mono:{one['mono']}",
        "--theme.redColor", C["negative"],
        "--theme.greenColor", C["positive"],
        "--theme.yellowColor", C["warning"],
        "--theme.blueColor", C["info"],
    ]  # fmt: skip


def app_css() -> str:
    """CSS for every app: SA type scale, quiet chrome, KPI strip, tabs, sidebar, expanders."""
    c, stone, dk = C, PALETTE["stone"], DARK
    css = f"""
    @import url('{GOOGLE_FONTS_URL}');
    html, body, [class*="css"] {{ font-family: {FONT_BODY}; }}
    [data-testid="stMainBlockContainer"] {{ max-width: 1280px; padding-top: 2.5rem;
        padding-bottom: 4rem; }}
    header[data-testid="stHeader"] {{ background: transparent; }}
    [data-testid="stHeaderActionElements"], [data-testid="stDecoration"] {{ display: none; }}

    /* type scale (SA 1.4): one display face for page and section titles, Plex for the rest */
    h1, h2, h3 {{ font-family: {FONT_DISPLAY} !important; font-weight: 500 !important;
        color: {c["primary"]} !important; letter-spacing: -0.01em; }}
    h2 {{ font-size: 28px !important; line-height: 1.2 !important; }}
    h3 {{ font-size: 22px !important; line-height: 1.3 !important; margin-top: 0.5rem; }}
    [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {{
        color: {c["muted"]} !important; opacity: 1 !important; font-size: 13px; max-width: 80ch; }}
    [data-testid="stMarkdownContainer"] p {{ max-width: 80ch; }}
    td, [data-testid="stMetricValue"], .num {{ font-variant-numeric: tabular-nums; }}
    code {{ font-family: {FONT_MONO}; }}

    /* page header */
    .sa-head {{ margin: 0 0 28px; }}
    .sa-brand {{ font-size: 14px; color: {c["muted"]}; margin-bottom: 18px; }}
    .sa-brand b {{ color: {c["primary"]}; font-weight: 600; margin-right: 10px; }}
    .sa-title {{ font-family: {FONT_DISPLAY}; font-weight: 500; font-size: 40px; line-height: 1.12;
        color: {c["primary"]}; letter-spacing: -0.02em; margin: 0 0 12px; padding: 0; }}
    .sa-question {{ font-size: 18px; line-height: 1.5; color: {c["text"]}; max-width: 72ch;
        margin: 0 0 14px; }}
    .sa-meta {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px 20px; font-size: 13px;
        color: {c["muted"]}; }}
    .sa-tag {{ display: inline-block; padding: 2px 10px; border: 1px solid {c["accent"]};
        border-radius: 999px; color: {c["accent"]}; font-weight: 600; font-size: 12px;
        letter-spacing: 0.04em; }}

    /* KPI strip: no boxes, hairline separators, value first */
    div[data-testid="stMetric"] {{ background: transparent !important; border-radius: 0 !important;
        padding: 2px 0 2px 16px !important; border-left: 1px solid {stone}; }}
    [data-testid="stMetricLabel"] p {{ font-size: 14px !important; color: {c["muted"]} !important;
        font-weight: 500; }}
    [data-testid="stMetricValue"] {{ font-size: 30px !important; font-weight: 500 !important;
        color: {c["text"]}; letter-spacing: -0.01em; }}

    /* tabs */
    [data-baseweb="tab-list"] {{ gap: 28px !important; border-bottom: 1px solid {stone}; }}
    [data-baseweb="tab"] {{ padding: 10px 0 !important; min-height: 44px; }}
    [data-baseweb="tab"] p {{ font-size: 15px !important; color: {c["muted"]}; }}
    [data-baseweb="tab"][aria-selected="true"] p {{ color: {c["primary"]}; font-weight: 600; }}
    [data-baseweb="tab-highlight"] {{ background: {c["primary"]} !important; height: 2px; }}
    [data-baseweb="tab-border"] {{ display: none; }}

    /* sidebar: Deep Forest brand column (SA dark roles: text Ivory 2, muted Dark Muted) */
    section[data-testid="stSidebar"] {{ background: {c["primary"]}; border-right: none; }}
    section[data-testid="stSidebar"] h1, section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {{ font-family: {FONT_BODY} !important;
        font-size: 16px !important; font-weight: 600 !important; color: {dk["text"]} !important;
        letter-spacing: 0; }}
    section[data-testid="stSidebar"] label p, section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] li {{ color: {dk["text"]}; }}
    section[data-testid="stSidebar"] label p {{ font-weight: 500; }}
    section[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
    section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {{
        color: {dk["muted"]} !important; }}
    section[data-testid="stSidebar"] :focus-visible {{ outline-color: {dk["focus"]} !important; }}
    [data-testid="stSidebarHeader"] img, [data-testid="stHeaderLogo"] {{ height: 40px; }}
    .sa-side-name {{ margin: -4px 0 20px; padding-bottom: 16px;
        border-bottom: 1px solid {PALETTE["muted-sage"]}; }}
    .sa-side-name b {{ display: block; font-family: {FONT_DISPLAY}; font-weight: 500;
        font-size: 20px; color: {dk["text"]}; }}
    .sa-side-name span {{ font-size: 13px; color: {dk["muted"]}; }}

    /* data-table disclosures read as links under the chart, not as boxes */
    [data-testid="stExpander"] details {{ border: none !important;
        border-top: 1px solid {stone} !important;
        border-radius: 0 !important; background: transparent; }}
    [data-testid="stExpander"] summary p {{ font-size: 14px; color: {c["primary"]};
        font-weight: 500; }}
    [data-testid="stPlotlyChart"] {{ margin-top: 12px; }}

    .stButton button, .stDownloadButton button {{ border-radius: 4px; border-color: {c["border"]};
        min-height: 44px; }}
    :focus-visible {{ outline: 2px solid {c["primary"]} !important; outline-offset: 3px; }}
    @media (max-width: 768px) {{ .sa-title {{ font-size: 30px; }}
        .info {{ border-left: none !important; padding-left: 0 !important; flex-basis: 45%; }}
        [data-testid="stMainBlockContainer"] {{ padding-top: 1.5rem; }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ transition: none !important;
        animation: none !important; }} }}
    """
    # st.markdown ends an HTML block at a blank line, so the CSS must have none.
    return " ".join(line.strip() for line in css.splitlines() if line.strip())


def brand_sidebar(st) -> None:
    """Brand column: C2 mono-reversed symbol (original SVG, untouched) plus the name as text.

    SA DS 1.1: on dark surfaces use the mono-reversed files; there is no reversed wordmark,
    so the name is plain interface text.
    """
    st.logo(str(ASSETS / "SA-C2-editorial-mono-reversed.svg"), size="large",
            icon_image=str(ASSETS / "SA-C2-editorial-mono-reversed.svg"))
    st.sidebar.markdown('<div class="sa-side-name"><b>Stephany Alves</b>'
                        "<span>Fintech Analytics Lab</span></div>", unsafe_allow_html=True)


def page_header(title: str, question: str, meta: list[str]) -> str:
    """Brief-style header (SA dashboard template): title, business question, scope."""
    from html import escape

    items = "".join(f"<span>{escape(m)}</span>" for m in meta)
    return (
        '<header class="sa-head">'
        f'<h1 class="sa-title">{escape(title)}</h1>'
        f'<p class="sa-question">{escape(question)}</p>'
        f'<div class="sa-meta"><span class="sa-tag">SYNTHETIC DATA</span>{items}</div>'
        "</header>"
    )


def style_figure(fig, *, height: int | None = None):
    """SA chart styling: left-aligned sans titles, legend on top, quiet grid, dark tooltip."""
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor=C["bg"],
        plot_bgcolor=C["bg"],
        font=dict(family=FONT_BODY, color=C["text"], size=13),
        title=dict(x=0, xanchor="left", y=0.98, yanchor="top", pad=dict(l=2),
                   font=dict(family=FONT_BODY, color=C["text"], size=16, weight=600)),
        colorway=CATEGORICAL,
        hoverlabel=dict(bgcolor=C["text"], bordercolor=C["text"],
                        font=dict(family=FONT_BODY, size=13, color=C["bg"])),
        legend=dict(orientation="h", x=0, xanchor="left", y=1.0, yanchor="bottom", title=None,
                    font=dict(size=12, color=C["muted"]), bgcolor="rgba(0,0,0,0)"),
        margin=dict(l=8, r=8, t=72, b=40),
        bargap=0.3,
    )
    if height is not None:
        fig.update_layout(height=height)
    fig.update_xaxes(showgrid=False, linecolor=C["axis"], ticks="outside", tickcolor=C["axis"],
                     ticklen=4, tickfont=dict(color=C["muted"], size=12), title_font=dict(size=12))
    fig.update_yaxes(gridcolor=C["grid"], linecolor=C["grid"], zerolinecolor=C["axis"],
                     tickfont=dict(color=C["muted"], size=12), title_font=dict(size=12,
                     color=C["muted"]))  # fmt: skip
    # facet titles sit on top of each panel: lift the legend above them so they never overlap
    if any(a.yref == "paper" and (a.y or 0) >= 1 for a in fig.layout.annotations):
        fig.update_layout(legend_y=1.08, margin_t=100)
        fig.update_annotations(font=dict(size=13, color=C["text"], weight=600))
    return fig


CONFIG_TOML = REPO_ROOT / ".streamlit" / "config.toml"


def streamlit_config_toml() -> str:
    """`.streamlit/config.toml` with the same theme as `streamlit_theme_args()`.

    Hosted runs (Streamlit Community Cloud) call `streamlit run` directly, so the CLI flags
    never reach them. Regenerate with `python -m fintech_lab.shared.brand`; a test keeps the
    committed file in sync with the tokens.
    """
    args = streamlit_theme_args()
    sections: dict[str, list[str]] = {"browser": ["gatherUsageStats = false"]}
    for flag, value in zip(args[::2], args[1::2], strict=True):
        section, key = flag[2:].rsplit(".", 1)
        sections.setdefault(section, []).append(f'{key} = "{value}"')
    body = "\n\n".join(f"[{s}]\n" + "\n".join(lines) for s, lines in sections.items())
    return ("# Generated by `python -m fintech_lab.shared.brand` from shared/design_tokens/"
            "sa_tokens.json.\n# Do not edit by hand.\n\n" + body + "\n")


if __name__ == "__main__":
    CONFIG_TOML.parent.mkdir(exist_ok=True)
    CONFIG_TOML.write_text(streamlit_config_toml(), encoding="utf-8", newline="\n")
    print(f"wrote {CONFIG_TOML}")
