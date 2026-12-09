# Contributing

## Before changing code

Read `PROGRESS.md`, `docs/decisions.md` and the relevant project section in `docs/BLUEPRINT.md`.
For design phases, wait for approval before implementation. For implementation phases, use the
acceptance criteria and existing tests.

## Required checks

```powershell
.\.venv\Scripts\Activate.ps1
ruff check --quiet .
pytest -q
```

Add the smallest focused test that proves the behavior being changed. Do not mark a check passed unless
it was executed.

## Data and documentation

- Label data `synthetic`, `derived` or `observed`.
- State grain and denominators for every KPI.
- Do not add real data or personal data without data-governance review.
- Do not invent screenshots, metrics, benchmarks or compliance statements.
- Update `PROGRESS.md` only after executed, verified work.

## Media

Read `MEDIA-RIGHTS.md` before adding or changing:

- images or screenshots;
- GIFs or videos;
- voice recordings;
- logos or visual identity assets;
- copied third-party materials.

Third-party licenses do not expand the owner's restrictions on original media.
