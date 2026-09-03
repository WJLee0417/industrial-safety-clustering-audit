# Data governance

## Data classification

| Classification | Repository treatment | Boundary |
| --- | --- | --- |
| Public synthetic data | Allowed when it satisfies the [synthetic schema contract](SYNTHETIC_DATA_CONTRACT.md). | Generated only from constructed rules and a documented seed. |
| Public aggregate outputs | Allowed only after disclosure review. | Must be aggregate-only, method-labelled, and free of small-cell disclosure. |
| Controlled actual data | Never committed or processed by public CI. | May be handled only in an approved controlled environment under data-use authorization. |
| Prohibited material | Never allowed in this repository. | Includes identifiers, raw survey data, row-level outputs, secrets, team-only material, and original slides or reports. |

The synthetic generator is the source of the committed CSV. It uses no source survey row, identifier, or parameter estimated from a restricted dataset.

## Prohibited content

Do not commit raw survey files, organization/workplace/respondent IDs, contact details, row-level cluster assignments, row-level weights or imputations, incident/outcome fields, credentials, team-only files, original presentations, or internal reports. Do not link a real-data checkout into this repository.

## Permitted outputs

`artifacts/public/` can contain aggregate metrics with an explicit method and seed after disclosure review. It must not contain microdata, records, labels, reversible intermediate files, or small cells that could create disclosure risk. Large binary artifacts are ignored by default.

## Required lineage and disclosure gates

Before every commit, run `python scripts/public_safety_check.py`, inspect `git status --short`, and review `git diff --cached --name-only`. Complete the [data-lineage template](DATA_LINEAGE_TEMPLATE.md) for any actual-data work and the [public disclosure review checklist](PUBLIC_DISCLOSURE_REVIEW.md) before a public release.

The scripted check blocks selected file types, paths, CSV headers, and obvious secrets. Passing it does **not** establish that privacy, confidentiality, disclosure, intellectual-property, or other rights review is complete; those require human review of the actual content and context.

## Real-data work

Any future approved analysis of controlled actual data requires a separate controlled environment, data-use authorization, and a disclosure-review process. It is outside this public repository and outside its CI. See [validation boundaries](VALIDATION_BOUNDARIES.md) for what public synthetic data can and cannot verify.
