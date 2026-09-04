# Industrial Safety Survey Typology: Audit-First Portfolio

> 산업안전보건 설문 특성의 내부 응답 패턴을 비지도 방식으로 유형화하고, 그 절차의
> 데이터 누수 방지·강건성·민감도·재현성·공개 안전성을 감사하는 프로젝트입니다.

> **Scope notice — public repository:** only constructed synthetic data and approved
> aggregate public artifacts are used. **This is not an accident-prediction model.** It does
> not predict future accidents, injuries, or workplace risk, and it must not be used for a
> worker score, workplace ranking, enforcement, insurance, employment, or operational decision.

## What this project does

The public workflow explores internal structure in five constructed, non-incident survey-like
features. It is a clean-room reconstruction and audit: it rejects prohibited fields, fits learned
transformations on development/train data only, reports aggregate diagnostics only, and can be
rerun from a fixed public configuration.

The central question is not “which cluster is true?” It is whether a candidate partition is
well-defined enough to describe within the stated configuration, and which assumptions make that
description change.

## What this project does not do

- It does not estimate accident probability, future outcomes, causality, or a safety-risk level.
- It has no external or future accident outcome labels and no persistent longitudinal linkage key
  connecting a survey response to a later outcome. Therefore supervised predictive evaluation is
  not available in this repository.
- It does not establish that a substantive real-world typology exists, that a result generalizes,
  or that a sample represents workplaces beyond this constructed example.
- It is not a deployed service, production system, real-time monitor, or MLOps claim.

## Key audit questions

| Audit question | Current public evidence | Boundary |
| --- | --- | --- |
| Are identifiers, outcomes, and existing labels blocked? | [Input validation](src/safety_typology/input_validation.py) and tests | Constructed public inputs only |
| Is learned state fit on train data only? | [Train-only protocol](docs/TRAIN_ONLY_VALIDATION.md) and tests | Holdout is an aggregate consistency diagnostic only |
| How does the partition vary across specifications? | [Public audit artifact](artifacts/public/summary.json) | Synthetic data only |
| Can the workflow be reproduced exactly? | [Manifest](artifacts/public/reproducibility_manifest.json), [verifier](scripts/verify_reproducibility_manifest.py), CI | Public files only |
| Is the public output safe to release? | [Disclosure checklist](docs/PUBLIC_DISCLOSURE_REVIEW.md) | Automation supports, but does not replace, human review |

## Audit findings status

### [VERIFIED TECHNICAL FACTS]

- Train-only preprocessing, candidate selection, and final fit are enforced before aggregate
  holdout consistency diagnostics. See the [implementation boundary](docs/TRAIN_ONLY_VALIDATION.md).
- Public outputs exclude record assignments, row distances, profiles, identifiers, and learned
  intermediate matrices. See [clean-room design](docs/CLEANROOM_PIPELINE.md).
- CI regenerates the synthetic input and public aggregate, then verifies their allowlisted
  SHA-256 manifest. See [workflow](.github/workflows/ci.yml) and
  [integrity contract](docs/REPRODUCIBILITY_AND_INTEGRITY.md).

### [VERIFIED PUBLIC AGGREGATE — SYNTHETIC]

The current [aggregate artifact](artifacts/public/summary.json) was generated from the committed
synthetic input and `configs/public_example.json` (seed `20260903`). Within this constructed
configuration, the train-only internal diagnostic selected candidate `k=2`; its recorded
silhouette is `0.614470` and its recorded resampling partition agreement (ARI) is `1.000000`.
Candidate `k=3` has a lower recorded silhouette and a lower, more variable partition-agreement
summary in the same synthetic audit.

**Interpretation:** these are internal diagnostics for a constructed example, not empirical
findings about workplaces. Adjusted Rand Index (ARI) means **cluster-partition agreement /
resampling stability diagnostic only**; it is not a predictive or risk-performance measure.

### Historical claim versus current audit

**Historical k=6 silhouette claim: NOT REPRODUCED IN CURRENT AUDIT.** The public audit does not
validate, replace, or confirm that earlier claim. Synthetic results verify code paths and
reproducibility only; they do not validate a historical empirical result.

## Robustness, sensitivity, missingness, and sample selection

The predefined public audit varies candidate `k`, random seed, resampling method, sampling
fraction, scaler, clustering algorithm, and missing-data handling. Its aggregate summary retains
sensitive and failed configurations rather than presenting a single setting as a natural type.
The [robustness audit](docs/ROBUSTNESS_AUDIT.md) records the exact scope and interpretation.

| Topic | Public status | Interpretation boundary |
| --- | --- | --- |
| Candidate counts | `k=2` and `k=3` audited | A selected configuration is not a true or optimal real-world cluster count. |
| Seeds, sampling, resampling | Audited in the synthetic workflow | Partition agreement can change with analytic choices. |
| Scaler and algorithm | Standard/robust scaling; K-means/Gaussian mixture | Different reasonable specifications can yield different partitions. |
| Missing-data handling | Median-imputation and complete-case code paths audited | Synthetic scenarios test code paths, not an actual missingness mechanism. |
| Sample selection | **NOT ESTIMABLE** from public synthetic information | No population frame, response flow, exclusion reasons, selection probabilities, or valid weights are available. |

Observed missingness patterns alone cannot determine whether an actual mechanism is MCAR, MAR, or
MNAR. Without the missing selection evidence listed above, the direction or magnitude of actual
sample-selection bias cannot be estimated or corrected.

## Synthetic case study

**Table 1. Public audit configuration and output boundary**

| Data | Method | Interpretation scope | Not evidence of |
| --- | --- | --- | --- |
| Synthetic, 240 constructed rows | Development/train-only fit; aggregate holdout diagnostics; predefined robustness audit | Demonstrates pipeline behavior and audit workflow | Workplace prevalence, individual profiles, accident risk, or external validity |

The case study exposes no individual response, persistent key, raw survey, or row-level cluster
assignment. The generated [summary](artifacts/public/summary.json) is an aggregate artifact, not
a case study of an actual organization.

## Public safety and governance

The automated [public-safety check](scripts/public_safety_check.py) is a guardrail against selected
blocked locations, file types, headers, and obvious secrets. It does **not** determine whether a
release satisfies context-dependent privacy, confidentiality, copyright, license, or other rights
obligations. Complete the [human disclosure review](docs/PUBLIC_DISCLOSURE_REVIEW.md) before any
publication.

| Required gate | Status in this repository |
| --- | --- |
| Privacy and disclosure | Human review required before a release |
| Copyright and license | No public license until ownership is resolved |
| Team/institutional ownership | Not independently verified here |
| Personal contribution | Not asserted without provenance verification |

See [data governance](docs/DATA_GOVERNANCE.md), [claim governance](docs/CLAIM_GOVERNANCE.md), and
[contribution and ownership guidance](docs/CONTRIBUTION_AND_OWNERSHIP.md).

## Reproducibility

The [manifest](artifacts/public/reproducibility_manifest.json) uses canonical JSON and hashes only
the allowlisted public synthetic input, configuration, and aggregate summary. The verifier rejects
unapproved paths, symlink escapes, unexpected public artifacts, actual-data metadata, and volatile
run metadata. A matching manifest shows public workflow integrity; it does not establish scientific
validity, privacy approval, or real-data reproducibility.

The supported interpreter version is sourced from [`.python-version`](.python-version); exact
direct dependencies are in `requirements.lock`. The CI command sequence matches the commands below.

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

## Methodology and limitations

The executable path is:

```text
Synthetic generator → leakage guard → development/train + holdout split
→ train-only preprocessor → clustering audit → aggregate reporter
→ public-safety check → manifest verification
```

Read the [methodology](docs/METHODOLOGY.md) for the threat model and audit stages, and the
[limitations](docs/LIMITATIONS.md) for outcome, linkage, identifiability, missing-data,
sample-selection, external-validity, synthetic-validation, and release constraints.

### Synthetic validation versus future approved analysis

| Synthetic validation can verify | Requires approved controlled actual-data access and release review |
| --- | --- |
| Schema and forbidden-column rejection; train-only fit; code paths; deterministic seed behavior; aggregate-only reporting; manifest and CI execution | Empirical cluster descriptions; actual missingness; sample selection; real-data robustness; approved aggregate case studies; any proposed actual-data release |

Authorization for controlled access would not permit actual rows, identifiers, raw survey material,
or restricted-derived parameters in this public repository or CI workflow.

## Portfolio narrative and contribution boundary

This portfolio demonstrates an audit-first analysis practice: the project makes the analysis
boundary, evidence trail, and uncertainty visible alongside the public workflow. It does not claim
unverified personal authorship of historical or team work. The current public clean-room code,
tests, artifacts, and documentation are the auditable evidence; any personal or team attribution
requires separate provenance and ownership verification.

## My contribution

Historical individual, team, and ownership contributions are **not independently verified** in
this public repository. This documentation therefore claims only the currently inspectable
clean-room reconstruction and audit evidence, not sole authorship of past work or authority to
reuse it. Any portfolio attribution should be reviewed against the applicable provenance and
ownership records before publication.

## Repository structure

```text
configs/                 public schema and audit configuration
data/synthetic/          constructed public input only
src/safety_typology/     validation, fitting, clustering, reporting, reproducibility modules
scripts/                 generation, pipeline, safety, and manifest commands
artifacts/public/        aggregate summary and reproducibility manifest
tests/                   synthetic-only behavioral and documentation tests
docs/                    methods, governance, boundaries, and limitations
.github/workflows/       public synthetic workflow CI
```

## Evidence index

| Claim class | Evidence |
| --- | --- |
| Verified technical fact | [Source](src/safety_typology/), [tests](tests/), [CI](.github/workflows/ci.yml) |
| Verified aggregate finding | [Public summary](artifacts/public/summary.json) and [manifest](artifacts/public/reproducibility_manifest.json) |
| Methodological interpretation | [Methodology](docs/METHODOLOGY.md) and [model card](docs/MODEL_CARD.md) |
| Limitation or not-estimable question | [Limitations](docs/LIMITATIONS.md) and [validation boundary](docs/VALIDATION_BOUNDARIES.md) |
| Historical claim | [Robustness audit](docs/ROBUSTNESS_AUDIT.md) |
