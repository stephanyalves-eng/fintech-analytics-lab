# data/

Generated, **synthetic** datasets land here (Parquet, DuckDB). Nothing here is versioned except this file.
Each generated dataset ships with a manifest (seed, generator version, schema, row counts, checksums).

## Governance labels

- `synthetic`: generated locally with a fixed seed and no real-person or real-merchant records.
- `derived`: calculated from synthetic source tables for marts, forecasts or reports.
- `observed`: reserved for records obtained from an external source; it requires a documented source,
  purpose and review before it may be used.

The repository is not evidence that any future external dataset is LGPD-compliant. Its intended purpose,
source, retention period and protection measures must be documented before use. See
`docs/data-governance.md`.
