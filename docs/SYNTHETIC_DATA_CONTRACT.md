# Synthetic data schema contract

## Scope and source boundary

This contract governs `data/synthetic/survey_example.csv` and frames returned by `make_synthetic_survey`. The generator accepts only a row count and random seed. It does not read, sample, mask, join, fit to, or calibrate against actual survey rows, identifiers, or parameters estimated from controlled actual data.

The fixed construction rules and constants in `src/safety_typology/synthetic.py` are the only generation inputs besides the seed and requested row count. The public generator in this repository is responsible for generating a conforming example; no statement about personal, team, or prior-project ownership is implied.

## Contract

| Column | Data type | Allowed values or range | Missing values |
| --- | --- | --- | --- |
| `sector` | string | `manufacturing` or `service` | Not allowed |
| `safety_climate` | float | 1.0–5.0 inclusive | Not allowed |
| `supervisor_support` | float | 1.0–5.0 inclusive | Not allowed |
| `hazard_awareness` | float | 1.0–5.0 inclusive | Not allowed |
| `training_access` | float | 1.0–5.0 inclusive | Not allowed |
| `participation` | float | 1.0–5.0 inclusive | Not allowed |

The columns must appear in the table order. The default random seed is `20260903`; callers may use another explicitly recorded integer seed for a separate constructed example. A seed makes this constructed generation reproducible; it is not an actual-data parameter.

## Forbidden columns

The dataset must not contain any identifier or restricted/row-level field, including `id`, `identifier`, `workplace_id`, `respondent_id`, `employee_id`, `record_id`, `cluster_label`, `incident`, `accident`, `injury`, `outcome`, `raw_survey`, or `raw_response`.

`validate_synthetic_schema` and its tests enforce column order, data types, value ranges, missing-value policy, and forbidden fields. The public pipeline separately rejects forbidden analysis inputs.
