# P3 · Fintech Experimentation & A/B Testing Lab

**Live app:** https://sa-ab-testing-lab.streamlit.app/

**Business question:** Does risk-based 3DS (B) increase conversion without worsening fraud, failures, latency,
cost or abandonment compared with mandatory 3DS (A)? All experiment data is synthetic and the economics are hypothetical.

```powershell
.\.venv\Scripts\Activate.ps1
python -m fintech_lab.p3_experiments.cli verify      # protocol matches the lock
python -m fintech_lab.p3_experiments.cli generate    # five scenarios -> data/p3 (not versioned)
python -m fintech_lab.p3_experiments.cli analyze     # locked analysis + scenario memos + report
python -m fintech_lab.p3_experiments.cli montecarlo  # type-I error and power
python -m fintech_lab.p3_experiments.cli dashboard   # http://localhost:8502
```

- Locked preregistered protocol: [docs/protocol.md](docs/protocol.md). Methods and limitations: [docs/methods.md](docs/methods.md).
- Scenario results: [reports/experiment_report.md](reports/experiment_report.md) and `reports/scenarios/<scenario>/decision_memo.md`.
- Running-app screenshots: `assets/screenshots/` (`app/capture_screenshots.py`).

![Experiment overview and protocol](assets/screenshots/01_overview_protocol_desktop.png)

## Responsible interpretation
- The scenarios show that the **analysis engine** distinguishes an effect, no effect, sample-ratio mismatch and missing data.
  They do not describe a real 3DS system or real-world performance.
- A confidence interval that includes zero is not evidence of no effect. An `undetermined` guardrail is not evidence of safety.
- The launch decision comes only from the locked protocol; economics and exploratory segments do not change it.
- Measured limitations (see `methods.md`): G2 has a type-I error of 0.028 (a small excess), and G4 power is 0.35,
  which limits the chance of a real-world launch decision being conclusive.
- Accessibility: automated axe-core audits report zero violations across the seven tabs and SRM scenario,
  with one `incomplete` item per screen for manual review. The partial keyboard smoke test is documented in
  `reports/keyboard_smoke.md`. Human keyboard and screen-reader testing remain `[TO VERIFY]`.
