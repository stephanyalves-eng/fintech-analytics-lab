# Fintech Analytics Lab

Portfolio of three fintech analytics projects built on **synthetic, explicitly labeled data**, local-first and reproducible.

| # | Project | Focus | Live app | Status |
|---|---|---|---|---|
| 01 | [Payment Intelligence & Transaction Optimization](projects/01-payment-intelligence/README.md) | Authorization rate, declines, retries, routing scenarios, advanced SQL | [Open](https://sa-payment-intelligence.streamlit.app/) | Done; independent audits (P1, M7); CI green on GitHub Actions |
| 02 | [TPV, Revenue & Margin Forecasting](projects/02-tpv-revenue-forecasting/README.md) | Daily mart, baselines vs ETS/SARIMA, rolling-origin backtest, budgets, scenarios, variance bridge, cockpit | [Open](https://sa-tpv-forecasting.streamlit.app/) | Done; independent audits (P2, M7); CI green on GitHub Actions |
| 03 | [Experimentation & A/B Testing Lab](projects/03-experimentation-lab/README.md) | Preregistered protocol, SRM, power, guardrails, launch decision | [Open](https://sa-ab-testing-lab.streamlit.app/) | Done; independent audits (P3, M7); CI green on GitHub Actions |

> No result is reported unless executed, tested code produced it. All data is synthetic: nothing here is real
> payment data or real-world performance. Revenue and margin figures are estimates `[TO VERIFY]`.
> CI (ubuntu, Python 3.12, pinned lock): ruff, `pytest -q`, P1 generate/check/build, P2 pipeline + independent audit with the
> committed frozen budgets and champions, P3 verify/generate/analyze, `pip-audit` on the lock, keyboard smoke and axe-core against the running dashboards. Last verified run: [44979047835](https://github.com/stephanyalves-eng/fintech-analytics-lab/actions/runs/44979047835).
> The latest cross-project review is [`docs/audit_m7_final.md`](docs/audit_m7_final.md); current state in [`PROGRESS.md`](PROGRESS.md).

| Payment Intelligence | TPV & Revenue Forecasting | A/B Testing Lab |
|---|---|---|
| ![P1 executive overview](projects/01-payment-intelligence/assets/screenshots/01_executive_overview_desktop.png) | ![P2 closing quarter](projects/02-tpv-revenue-forecasting/assets/screenshots/01_closing_desktop.png) | ![P3 overview and protocol](projects/03-experimentation-lab/assets/screenshots/01_overview_protocol_desktop.png) |

Screenshots are captured from the running apps by `projects/*/app/capture_screenshots.py`.

[![Watch the 75 s project video](docs/media/video/thumbnail_1920x1080.png)](docs/media/video/fintech_analytics_lab_1080p.mp4)

Project video (75 s, narrated, English subtitles), covers and app GIFs: [docs/media](docs/media/README.md).

The live apps run on Streamlit Community Cloud (free tier): they sleep when idle and take a moment to wake. Deploy notes: [docs/deploy.md](docs/deploy.md).

## Setup (Windows)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-lock.txt   # pinned versions used for committed outputs
python -m pip install -e . --no-deps
ruff check .
pytest -q                                        # ~2-4 min (includes the P2 pipeline test)
```

## Run each project

```powershell
# P1: generate data, build DuckDB marts, open the dashboard (:8501)
python -m fintech_lab.p1_payments.cli dashboard

# P2: mart -> backtest -> holdout -> budget v2 -> closing report; then the cockpit (:8503)
python -m fintech_lab.p1_payments.cli generate          # P2 reads the P1 dataset
python -m fintech_lab.p2_forecasting.cli pipeline
python -m fintech_lab.p2_forecasting.cli dashboard
python -m fintech_lab.p2_forecasting.cli audit          # independent recompute from raw P1

# P3: verify the locked protocol, generate 5 scenarios, run the locked analysis, dashboard (:8502)
python -m fintech_lab.p3_experiments.cli verify
python -m fintech_lab.p3_experiments.cli generate
python -m fintech_lab.p3_experiments.cli analyze
python -m fintech_lab.p3_experiments.cli dashboard
```

## Layout

```text
src/fintech_lab/      shared + per-project Python packages
projects/<nn-name>/   sql, app, configs, reports, docs, assets per project
shared/               SA Design System 2.0 tokens (`sa_tokens.json`; rules in `SA_DESIGN_SYSTEM.md`) and the vendored axe-core used for a11y checks
tests/                unit and integration tests
data/                 generated data (not versioned)
docs/                 blueprint, decision log, audit reports
```

## License

MIT (code). Synthetic datasets are generated locally and are not real payment data.
Third-party components (including the vendored axe-core, MPL-2.0) are listed in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
