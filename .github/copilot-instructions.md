# Copilot instructions

## Repository context

This is a local-first fintech analytics portfolio:

- P1: Payment Intelligence & Transaction Optimization
- P2: TPV, Revenue & Margin Forecasting
- P3: Experimentation & A/B Testing Lab

Read `PROGRESS.md` and `docs/decisions.md` before starting work. Read only the relevant blueprint section;
do not reproduce or inspect unrelated sections of `docs/BLUEPRINT.md`.

## Required guardrails

- Use Python 3.12, the existing `.venv`, DuckDB, SQL, Pandas, NumPy, SciPy, Statsmodels, Plotly,
  Streamlit, pytest and Ruff.
- Do not provision paid cloud resources or require API keys.
- Keep generated data synthetic and explicitly labeled.
- Do not invent metrics, screenshots, benchmarks, results, certifications or legal conclusions.
- Preserve fixed seeds and deterministic builds.
- Mark unverified information with `[TO VERIFY]`; do not convert it into a definitive claim.
- State KPI grain and denominator.
- Avoid retry double counting, data leakage and unjustified causal language.
- Use `ruff check --quiet .` and `pytest -q` for validation.

## Data and privacy

- Data sources must have a documented origin and purpose.
- Synthetic, observed and derived data are distinct labels.
- Do not add real or potentially identifying data without data-governance review.
- Do not claim LGPD or another law compliance without sufficient evidence and owner or legal review.
- Voice, face and voice-clone content may contain personal data and require media-rights review.

## Media and rights

- Read `MEDIA-RIGHTS.md` before creating or updating media.
- Original images, videos, GIFs, voice recordings and identity assets require prior express written
  authorization for reproduction, republication, distribution, adaptation or AI reuse.
- This restriction does not alter the source-code license.
- Third-party media remains subject to its own license.
- Unconfirmed authorship or license must receive `[TO CONFIRM]`.

## Design

- Follow `shared/design_tokens/SA_DESIGN_SYSTEM.md` and `shared/design_tokens/sa_tokens.json`.
- Use `fintech_lab.shared.brand`; do not place hex colors outside the token source.
- Do not add logos or brand assets not confirmed by the owner.

## Changes and completion

- Make the smallest complete change that satisfies the acceptance criterion.
- Add focused tests for new behavior.
- Update directly related documentation.
- Update `PROGRESS.md` only after executed work, in ten lines or fewer for the step.
- Suggest a commit message, but do not create the commit unless requested.
