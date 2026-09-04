# Limitations and non-estimable questions

## Outcome ground truth and longitudinal linkage

No external or future accident outcome labels are available in the public workflow. No persistent
longitudinal linkage key is available to connect a survey response to a later outcome. Accident
prediction performance therefore cannot be evaluated here.

## Cluster identifiability and specification sensitivity

Internal clustering diagnostics do not identify a uniquely true partition. Candidate count, seed,
resampling, sample fraction, scaler, algorithm, and missing-data handling can alter a partition.
The historical k=6 silhouette claim was not reproduced in the current audit.

## Missing data and sample selection

The constructed public input cannot characterize actual missingness or response behavior. Observed
patterns alone cannot establish MCAR, MAR, or MNAR. Without a population frame, invitation and
response flow, exclusion reasons, selection probabilities, or valid weights, actual
sample-selection bias is not estimable or correctable from this repository.

## External validity and synthetic boundary

No independent external population or outcome evaluation is provided. Synthetic validation checks
software behavior, public-output boundaries, and reproducibility; it is not empirical validation
of a workplace pattern, prevalence, causal effect, or accident-risk relationship.

## Public-release constraints

Automated checks cannot make a release decision. Any material proposed for release requires human
privacy, confidentiality, disclosure, copyright, license, ownership, and contribution review in
the appropriate controlled process.
