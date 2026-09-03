# Validation boundaries

## Verifiable with public synthetic data

- The synthetic generator is deterministic for a given seed and row count.
- Generated data conform to the published schema contract and omit forbidden columns.
- The public pipeline accepts contracted inputs, rejects selected forbidden inputs, and writes aggregate-only diagnostics.
- The public example can be rerun with the documented dependencies and configuration.

These checks establish behavior of the public, constructed example only.

## Verifiable only after actual-data approval

The following require active data-use authorization and an approved controlled environment: assessment of actual-data quality; provenance; measurement and missingness behavior; sampling or representativeness; distributional characteristics; fit to the intended population; and disclosure safety of a proposed actual-data-derived aggregate.

No approval for controlled actual-data access permits its rows, identifiers, row-level outputs, raw survey material, or parameters estimated from it to be used by this public generator, repository, or CI workflow. These boundaries do not support claims of accident prediction, risk grading, or external validity.
