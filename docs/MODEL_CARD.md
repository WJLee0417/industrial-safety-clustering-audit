# Model card: synthetic safety-characteristic typology audit

## Intended use

The demonstrator standardizes five synthetic survey-like features, runs K-means for several candidate counts, and reports aggregate silhouette and resampling adjusted-Rand-index diagnostics. Its intended use is code review and reproducibility education.

## Not intended for use

It is not an accident predictor, a causal model, a workplace risk score, a screening tool, or a basis for enforcement, insurance, employment, funding, or operational decisions.

## Inputs and outputs

Inputs are non-incident, numeric, synthetic safety-characteristic variables. The public output is a JSON summary containing counts and aggregate candidate metrics. Record-level assignments are intentionally not returned or written.

## Evaluation

Silhouette summarizes separation in the constructed feature space. Resampling ARI summarizes agreement with a reference clustering under this particular sampling procedure. Neither metric establishes generalization, fairness, causal validity, or safety impact.

Candidate-count selection is limited to a discovery-stage internal diagnostic. It does not demonstrate that a substantive typology exists, and it is not an accident-risk finding.

The pipeline now splits constructed input deterministically into development/train and holdout partitions. Preprocessing, candidate selection, and final clustering fit use development/train only. Holdout is used only for aggregate out-of-sample consistency diagnostics; it does not evaluate future accidents or incident outcomes.

## Risks and mitigations

Cluster solutions are sensitive to feature construction, scaling, sample composition, missing-data handling, and algorithm configuration. This repository uses a fixed public configuration, neutral labels, forbidden-column validation, synthetic-only tests, and aggregate-only reporting. These controls reduce disclosure and overclaiming risk; they do not make a cluster a stable real-world category.
