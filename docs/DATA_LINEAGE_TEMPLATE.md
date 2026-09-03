# Controlled actual-data lineage template

Use this template only for an approved actual-data activity in its controlled environment. Do not place completed lineage records, actual values, identifiers, or row-level extracts in this public repository.

## Activity record

- Activity identifier: `[controlled-environment reference]`
- Purpose and approved analytical question: `[describe without copying data]`
- Data classification: `Controlled actual data`
- Data-use authorization reference and expiry: `[controlled record]`
- Controlled environment reference: `[approved environment]`
- Authorized roles: `[roles only; no personal information]`
- Source-system reference: `[controlled record]`
- Access date range: `[date range]`
- Approved transformations and aggregate outputs: `[controlled record]`
- Retention, deletion, and audit requirements: `[controlled record]`

## Lineage gate

Before data access, confirm that the authorization is active and that the environment is approved for the stated data classification. Record each transfer, transformation, and output only in the controlled record system. No actual data, identifiers, row-level results, restricted-derived parameters, or approval evidence may be copied into this public repository.

## Release linkage

If an aggregate output is proposed for public release, create a separate disclosure-review record using [the public disclosure review checklist](PUBLIC_DISCLOSURE_REVIEW.md). Approval to use actual data is not by itself approval to publish any output.
