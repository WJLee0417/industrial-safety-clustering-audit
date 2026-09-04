# Methodology: public synthetic typology audit

## Research question and analysis scope

The public workflow asks whether a constructed configuration can be executed, audited, and
reproduced while keeping a strict separation between aggregate diagnostics and prohibited
record-level information. It explores internal structure in synthetic non-incident survey-like
features; it does not ask whether an accident will occur.

## Data and public-output boundary

Only the contracted synthetic CSV, public configuration, aggregate JSON summary, and public
manifest are in scope. Actual rows, identifiers, raw survey material, outcome variables,
restricted-derived parameters, and row-level outputs remain outside the public workflow.

## Leakage threat model and train-only fit

The input validator rejects identifiers, persistent linkage keys, outcome variables, and existing
cluster labels. A deterministic development/train and holdout split is made before learned state is
created. Imputation, scaling, category vocabularies, candidate diagnostics, candidate selection,
and final clustering fit use development/train rows only. The frozen fit assigns holdout rows only
to produce aggregate consistency diagnostics. See [the detailed protocol](TRAIN_ONLY_VALIDATION.md).

## Candidate clustering and internal diagnostics

Candidate counts are compared with train-internal silhouette and resampling partition agreement.
ARI denotes agreement between cluster partitions under the stated resampling procedure. It is not a
prediction-performance or risk-performance measure. A selected candidate is a reference
configuration for this audit, not proof of a natural or substantive type.

## Robustness, sensitivity, missingness, and selection

The audit predefines candidate counts, seeds, resampling methods, sampling fractions, scalers,
algorithms, and missing-data handling. It records aggregate summaries and safe failures without
using holdout rows to choose a configuration. Synthetic missingness scenarios validate code paths;
they do not identify an actual missingness mechanism. Actual sample-selection bias is not estimable
without a population frame, invitation/response flow, exclusion reasons, selection probabilities,
or valid weights.

## Reproducibility and interpretation boundary

The public manifest binds the committed synthetic input, public configuration, and aggregate report
to SHA-256 digests. It verifies a rerun of this constructed workflow, not empirical correctness,
external validity, disclosure approval, or a historical result. The previously reported k=6
silhouette finding was not reproduced in the current audit.
