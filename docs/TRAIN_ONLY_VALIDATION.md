# Train-only validation protocol

## Deterministic split and fit boundary

The public synthetic dataset is deterministically divided into development/train and holdout partitions using the configured seed and holdout fraction. The public artifact records only the seed, split ratio, and aggregate row counts; it never records row indexes, identifiers, or split membership.

All learned processing is fitted exclusively on development/train rows:

- median imputation statistics;
- scaling parameters;
- categorical vocabularies and the unknown-category policy;
- candidate K-means models and candidate-count selection; and
- the final K-means model.

The resulting preprocessor and selected clustering model are frozen before holdout processing. A holdout-only category maps to an all-zero encoded vector and does not expand the train vocabulary. Holdout values cannot change imputation statistics, scaling parameters, candidate diagnostics, selected candidate count, or final-model parameters.

## Holdout semantics

The holdout partition is used only for out-of-sample consistency diagnostics of the already-defined preprocessing and clustering procedure. It is not an accident-prediction evaluation set, not a future-incident outcome evaluation set, and not a source for selecting a candidate count or changing model settings.

No external or future industrial-accident outcome labels are available or used. The project does not calculate supervised accuracy, AUC, F1, precision, or recall. Resampling Adjusted Rand Index remains a train-internal partition-agreement diagnostic and is never described as accuracy.

## Leakage guard

The executable input validator fails closed when it finds normalized, case-insensitive forbidden names or aliases for outcome variables, identifiers, persistent linkage keys, and existing labels. It also rejects a schema that marks an identifier as configured input. The failure reports the detected column names and categories, but never values.

## Public audit metadata

The public aggregate report contains train and holdout counts, split ratio, seed, feature count, candidate values and selection criterion, selected candidate count, preprocessor method, fit scope, and holdout aggregate assignment counts/proportions. It deliberately excludes row-level assignments, distances, profiles, identifiers, matrices, trained/holdout row lists, and learned numeric statistics.
