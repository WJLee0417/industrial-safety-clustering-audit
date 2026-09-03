# Clean-room audit pipeline

## Independent public workflow

This pipeline is built from constructed synthetic input and public configuration only. It does not reuse prior-project code, data, reports, numerical results, or restricted-derived parameters. Its purpose is reproducible software behavior and aggregate diagnostic review, not accident prediction, risk grading, production deployment, or real-time monitoring.

## Module responsibilities

| Module | Responsibility | Public boundary |
| --- | --- | --- |
| `configuration.py` | Parses the declared input schema, features, seed, candidate counts, and algorithm settings. | Rejects unsupported settings. |
| `input_validation.py` | Rejects outcome variables, identifier fields, existing cluster labels, and schema mismatches. | Never returns input rows. |
| `splitting.py` | Creates the deterministic development/train and holdout partitions. | Row membership remains internal and is never serialized. |
| `preprocessing.py` | Fits imputation, scaling, and category vocabularies on train, then transforms both partitions. | The matrix and fitted values are internal-only and are not persisted. |
| `clustering.py` | Computes train-only K-means candidate diagnostics, selection, and final fit. | Labels and row-level state remain internal; only aggregate metrics leave the module. |
| `train_only.py` | Enforces the split → train-only fit → frozen holdout assignment sequence. | Its audit state is internal and has no public serializer. |
| `reporting.py` | Curates and writes the public JSON report. | Allows only counts, aggregate metrics, method metadata, and a warning. |
| `pipeline.py` | Coordinates those stages. | Returns the same aggregate-only report shape. |

## Configuration boundary

`configs/public_example.json` contains only the input schema, feature list, random seed, candidate cluster counts, and K-means/internal-diagnostic settings. It does not contain data locations beyond the repository's fixed public script path, row-level filters, target variables, training partitions, deployment settings, or private credentials.

## Interpretation boundary

Candidate-count selection compares train-only internal discovery diagnostics for this constructed input. A selected candidate count is not evidence that a real-world type exists, is stable outside this example, or has any relationship to accident risk. Holdout diagnostics cannot change the selected candidate or cause a refit.
