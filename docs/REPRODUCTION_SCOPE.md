# Reproduction scope

## Claim boundary

This is a clean-room reconstruction of a minimal public workflow informed by a read-only methodological review. It reproduces no prior data, code, numeric result, figure, label, or proprietary artifact.

The only supported claim is that the included synthetic workflow can be rerun deterministically to produce aggregate internal clustering diagnostics. It does not reproduce or validate results from an inaccessible survey dataset.

## Explicit exclusions

- No future accident, injury, or incident prediction.
- No use of accident information as a feature, target, or label.
- No row-level output, entity ranking, or high-risk designation.
- No assertion of API, MLOps, XAI, real-time, deployment, or operational capability.
- No external validity, causal inference, or population prevalence claim.

## Validation boundary

Synthetic data can verify deterministic generation, schema conformance, forbidden-column rejection, pipeline execution, aggregate-only output behavior, and reproducibility of this constructed example. It cannot verify properties of actual survey data, including measurement quality, missingness patterns, representativeness, distributional fit, disclosure safety for a proposed release, or real-world performance.

Those actual-data questions may be evaluated only after the required data-use approval and only in an approved controlled environment. They are not public-CI checks and do not authorize importing actual data or any derived restricted parameters into this repository. See [validation boundaries](VALIDATION_BOUNDARIES.md).

## Reproducible path

Run the synthetic generator, then the pipeline with `configs/public_example.json`. The random seed and package versions are fixed. Run tests, Ruff, and the public-safety check as shown in the README.

## Interpretation protocol

Describe results as *internal safety-characteristic typology diagnostics on synthetic data*. Report feature choices, scaling, candidate counts, seed, sample fraction, and failures or sensitivity findings. Do not translate a cluster into a safety outcome claim.
