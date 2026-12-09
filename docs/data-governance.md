# Data Governance

## Confirmed data status

- P1: locally generated synthetic payments data.
- P2: locally derived synthetic TPV, refunds, chargebacks, costs and budgets.
- P3: locally generated synthetic A/B experiment events and hypothetical economics.
- No third-party payment dataset is used. The Olist dataset in the blueprint is not used.

## Required metadata

Every generated or imported dataset should record:

| Field | Requirement |
|---|---|
| Origin | `observed`, `synthetic` or `derived` |
| Purpose | Why the data is collected or generated |
| Source | Generator, upstream table or external provider |
| Grain | One row represents what entity and period |
| Time basis | Creation time, event time or cut-off |
| Storage | Local path, snapshot or service |
| Retention | Confirmed period or explicit `[TO CONFIRM]` |
| Protection | Access, encryption and deletion measures |
| Legal review | Required status for personal or observed data |

## Synthetic data controls

- Use fixed seeds and deterministic generators.
- Label synthetic and derived data prominently.
- Preserve manifests, hashes and generation versions.
- Reconcile retries and aggregates to avoid double counting.
- Prevent holdout, cut-off or future information from leaking into model selection.
- Keep scenario and economic assumptions separate from measured metrics.

## Personal data and LGPD

LGPD applies to the treatment of personal data. It is not a general prohibition on copying media.
Images, video and voice may contain personal data when they identify or enable identification.

Before adding real, observed or potentially identifying data:

1. document the source and purpose;
2. identify the category of data;
3. confirm whether consent or another legal basis applies;
4. define access and retention;
5. confirm protection and deletion measures;
6. complete a review before implementation or publication.

Until those facts are confirmed, the repository must mark the item as `[TO CONFIRM]` and must not claim
LGPD compliance.
