# Data governance

## Public-data boundary

This repository may contain only fully synthetic examples and aggregate diagnostic outputs generated from them. The synthetic generator is the source of the committed CSV and uses no source survey row, identifier, or parameter estimated from a restricted dataset.

## Prohibited content

Do not commit raw survey files, organization/workplace/respondent IDs, contact details, row-level cluster assignments, row-level weights or imputations, incident/outcome fields, credentials, team-only files, original presentations, or internal reports. Do not link a real-data checkout into this repository.

## Permitted outputs

`artifacts/public/` can contain small aggregate metrics with an explicit method and seed. It must not contain microdata, records, labels, or reversible intermediate files. Large binary artifacts are ignored by default.

## Review gate

Before every commit, run `python scripts/public_safety_check.py`, inspect `git status --short`, and review `git diff --cached --name-only`. The scripted check is a guardrail, not a substitute for human disclosure review.

## Real-data work

Any future approved analysis of restricted survey data requires a separate controlled environment, data-use authorization, and a disclosure-review process. It is outside this public repository and outside its CI.
