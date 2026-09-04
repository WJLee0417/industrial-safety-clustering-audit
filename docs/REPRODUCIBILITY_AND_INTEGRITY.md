# Public workflow reproducibility and integrity

## Reproducible public scope

The supported workflow is limited to the generated synthetic input, the public configuration,
and the aggregate public summary. The command sequence is:

```powershell
python scripts/generate_synthetic_data.py
python scripts/run_pipeline.py
python scripts/generate_reproducibility_manifest.py
python scripts/verify_reproducibility_manifest.py
```

The interpreter version is sourced from `.python-version`; `pyproject.toml` constrains the same
minor version and CI uses the version file. Exact direct Python dependencies are in
`requirements.lock`.

## Deterministic manifest contract

`artifacts/public/reproducibility_manifest.json` is canonical JSON with a schema version, Python
runtime version, declared random seed, and SHA-256 values for exactly these repository-relative
paths:

- `data/synthetic/survey_example.csv`
- `configs/public_example.json`
- `artifacts/public/summary.json`

The verifier rejects paths outside that allowlist, absolute paths, parent traversal, symlinks,
schema changes, hash mismatches, actual-data metadata, volatile timestamps or run identifiers,
and extra generated files in `artifacts/public` (the repository's `.gitkeep` scaffold is ignored).
It never hashes or records a real-data path, data-derived parameter, identifier, restricted-data
count, or restricted-data metadata.

## Interpretation boundary

Repeated matching hashes show only that this constructed public workflow reproduced the same
public synthetic input, configuration, and aggregate artifact. They do not establish external
validity, accident prediction performance, real-data reproducibility, or disclosure safety. A
separate approved controlled environment and the human disclosure review remain required for any
actual-data work.
