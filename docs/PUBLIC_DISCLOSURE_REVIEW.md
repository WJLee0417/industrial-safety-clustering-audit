# Public disclosure review checklist

Complete this human review before publishing a dataset, artifact, code change, issue attachment, release asset, or documentation update. Record the completed review in the appropriate controlled process, not in this public repository when the record itself is restricted.

- [ ] Confirm the proposed material has its data classification and a documented public-release purpose.
- [ ] Check for direct and indirect identifiers, including workplace, respondent, employee, record, contact, and quasi-identifier fields.
- [ ] Check that no raw survey, source extract, or masked actual survey response is included.
- [ ] Check that no row-level result, assignment, label, weight, imputation, intermediate, or reversible record-level artifact is included.
- [ ] Review aggregates for small cells, differencing risk, sparse combinations, and any applicable disclosure thresholds.
- [ ] Check for secrets, credentials, tokens, connection strings, and private configuration.
- [ ] Check for team-only outputs, internal reports, unpublished analyses, and restricted-derived parameters.
- [ ] Check that no original slide deck, report, presentation, or source document has been included without separate release clearance.
- [ ] Review privacy, confidentiality, contractual, copyright, licensing, and other rights constraints in the material's context.
- [ ] Confirm that any statements about validation stay within the [validation boundary](VALIDATION_BOUNDARIES.md).

The automated `scripts/public_safety_check.py` check is a useful guardrail for selected filenames, paths, headers, and obvious secrets. It cannot complete this review or determine whether context-dependent privacy, disclosure, or rights obligations are satisfied.
