# Robustness, sensitivity, and missingness audit

## Predefined audit dimensions

The audit uses configuration-defined candidate counts, seeds, resampling methods, sampling fractions, scalers, clustering algorithms, and missing-data strategies. It records aggregate internal silhouette distributions, aggregate cluster sizes with small-cell suppression, partition-agreement summaries only for comparable observations, and safe failure categories. A failed or sensitive configuration is an audit finding, not a reason to remove it.

K-means and Gaussian mixture runs support distinct reasonable specification choices. Agglomerative clustering is supported for train-only structure diagnostics when configured, but it has no holdout-assignment path and is not forced into one. No audit run uses holdout rows for fitting, scaler choice, candidate selection, or algorithm choice.

## Missingness and sample selection

Missingness output is aggregate-only: overall and feature-level rates, row missing-count distribution, suppressed pattern frequencies, and complete-case retention. Complete-case and predefined median-imputation paths are compared without ranking either as inherently better. Synthetic missingness scenarios test code paths only; they do not represent actual response mechanisms.

No population frame, invitation/response flow, exclusion reasons, selection probabilities, or valid sample weights are available in this public synthetic repository. Actual sample-selection bias is therefore **NOT ESTIMABLE** and cannot be corrected here.

## Interpretation limits

Adjusted Rand Index means cluster partition agreement or resampling stability only. It is not accuracy or accident-prediction performance. The historical k=6 silhouette claim was not reproduced in the current audit; synthetic results do not validate, replace, or confirm that historical claim.
