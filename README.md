# Workplace Safety Survey–Based Safety-Characteristic Typology and Reproducibility Audit

> 산업안전보건 설문 기반 안전특성 유형화 및 재현성 감사

This public-safe, clean-room repository demonstrates a narrow analytical workflow for clustering *survey-based internal safety characteristics*. It is an audit and reproducibility scaffold, not a system for predicting future accidents or ranking individual workplaces.

## Purpose

The repository provides an inspectable baseline for:

- generating a clearly labelled synthetic survey-like dataset;
- fitting unsupervised typologies from non-incident survey features only;
- comparing candidate cluster counts with internal validity metrics; and
- reporting aggregate stability diagnostics without publishing record-level assignments.

The implementation was written independently for this repository. It does not copy prior project code, data, reports, presentations, or restricted materials.

## Verifiable scope and prohibited interpretations

The pipeline uses only constructed safety-characteristic features. It explicitly rejects columns that denote incidents, outcomes, identifiers, or pre-existing cluster labels.

It must **not** be presented as any of the following:

- a future industrial-accident prediction model;
- evidence that a typology identifies high- or low-risk workplaces;
- causal evidence that a survey characteristic changes accident outcomes; or
- an API, MLOps, XAI, surveillance, or production safety service.

Cluster names are intentionally neutral (`Type 1`, `Type 2`, …). Their numeric identity can change across refits, and internal clustering metrics do not establish real-world validity.

## Data policy

Only synthetic data are included. `data/synthetic/survey_example.csv` is generated from documented constructed distributions and a fixed seed; it is not sampled, masked, or derived from a real survey. Its columns, types, ranges, missing-value policy, forbidden fields, seed, and generation responsibility are defined in the [synthetic data contract](docs/SYNTHETIC_DATA_CONTRACT.md).

Never add raw survey responses, workplace or respondent identifiers, row-level labels, contact information, credentials, internal reports, or original slide decks. Real data, if ever accessed under a separate authorization, must stay in an approved controlled environment and must not be used by the public CI workflow. Releases require the [public disclosure review checklist](docs/PUBLIC_DISCLOSURE_REVIEW.md); the automated safety check is not a complete privacy or rights review.

## Reproduce the public example

The supported interpreter version is defined once in [`.python-version`](.python-version).
`pyproject.toml` constrains the same Python 3.12 minor version, and CI reads that file
directly. Install the exact direct dependencies from `requirements.lock`.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.lock
.\.venv\Scripts\python scripts/generate_synthetic_data.py
.\.venv\Scripts\python scripts/run_pipeline.py
.\.venv\Scripts\python scripts/generate_reproducibility_manifest.py
.\.venv\Scripts\python scripts/verify_reproducibility_manifest.py
.\.venv\Scripts\python scripts/public_safety_check.py
.\.venv\Scripts\python -m pytest
.\.venv\Scripts\python -m ruff check .
```

The pipeline writes only aggregate metrics to `artifacts/public/summary.json`. The output deliberately contains no input rows or record-level cluster assignments. The committed reproducibility manifest records SHA-256 digests only for the public synthetic input, public configuration, and aggregate summary. It rejects absolute paths, symlink escapes, unexpected public artifacts, actual-data metadata, and volatile run metadata. These automated checks support reproducibility; they do not replace the required human privacy, disclosure, and rights review.

The [reproducibility and integrity contract](docs/REPRODUCIBILITY_AND_INTEGRITY.md) describes
the manifest allowlist, hash-verification boundary, and the limits of a matching public run.

## Clean-room pipeline boundary

The public workflow is modular: declared-schema validation, internal-only feature preprocessing, internal-only clustering diagnostics, and aggregate report writing have separate responsibilities. The configuration declares only the input schema, feature list, seed, candidate counts, and algorithm settings. Public return values and files contain only aggregate metrics, method metadata, and an interpretation warning; they never contain record assignments, distances, profiles, identifiers, or intermediate matrices.

Candidate-count selection is a discovery-stage internal diagnostic. It does not prove that a substantive type exists and does not establish accident risk. This repository implements deterministic train/holdout validation, but not operational deployment or real-time monitoring. See the [clean-room pipeline design](docs/CLEANROOM_PIPELINE.md) and [train-only validation protocol](docs/TRAIN_ONLY_VALIDATION.md).

## Train-only validation boundary

The dataset is deterministically divided into development/train and holdout partitions. All learned preprocessing parameters, category vocabularies, candidate-model diagnostics, candidate selection, and final clustering fit use only the development/train partition. The frozen pipeline then transforms and assigns holdout rows for aggregate consistency diagnostics.

The holdout partition is used only to assess out-of-sample consistency of the preprocessing and clustering procedure. It is not an evaluation of accident prediction or future incident outcomes. No external or future industrial-accident outcome labels are available or used.

## Robustness and sensitivity audit

Cluster robustness is assessed across predefined candidate counts, random seeds, resampling settings, sampling fractions, scalers, clustering algorithms, and missing-data strategies. Each audit run uses development/train rows only; audit findings cannot alter the frozen holdout procedure or selected model.

Adjusted Rand Index, when comparable rows exist, is used only as a cluster-partition agreement or resampling-stability diagnostic. Sensitivity analyses compare predefined processing and clustering specifications; they do not measure accident-prediction performance. Without a population frame, invitation/response flow, exclusion reasons, selection probabilities, or valid weights, the magnitude and direction of sample-selection bias cannot be estimated or corrected.

The historical k=6 silhouette claim was not reproduced in the current audit. Synthetic-data results do not validate or replace that historical claim. See [robustness audit methodology](docs/ROBUSTNESS_AUDIT.md).

## Core limitations

- Synthetic results demonstrate software behavior only; they do not validate a substantive finding.
- Cross-sectional survey measures cannot establish time order or causality.
- Silhouette, inertia, and resampling agreement are internal diagnostics, not external validity.
- Missingness, measurement choices, sampling design, scaling, and clustering algorithm choice can materially alter typologies.

## Repository exclusions

This repository excludes raw and restricted data, IDs, row-level outputs, personal information, proprietary or team-only material, original presentations, and any claimed accident-outcome model. See [data governance](docs/DATA_GOVERNANCE.md), the [schema contract](docs/SYNTHETIC_DATA_CONTRACT.md), [validation boundaries](docs/VALIDATION_BOUNDARIES.md), [reproduction scope](docs/REPRODUCTION_SCOPE.md), and [ownership guidance](docs/CONTRIBUTION_AND_OWNERSHIP.md).

No license is supplied at this stage because code ownership has not yet been finalized.
