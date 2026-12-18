"""Read-only checks of public synthetic data. Run from a clean checkout with Python 3.12."""

from __future__ import annotations

import hashlib
import io
import json
import os
import platform
import sys
from collections import Counter
from dataclasses import replace
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.cluster import KMeans  # noqa: E402
from sklearn.metrics import adjusted_rand_score  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from safety_typology.configuration import load_pipeline_config  # noqa: E402
from safety_typology.input_validation import validate_public_input  # noqa: E402
from safety_typology.pipeline import analyze_with_robustness  # noqa: E402
from safety_typology.preprocessing import fit_preprocessor  # noqa: E402
from safety_typology.reproducibility import (  # noqa: E402
    MANIFEST_RELATIVE_PATH,
    PUBLIC_WORKFLOW_FILES,
    verify_manifest,
)
from safety_typology.synthetic import make_synthetic_survey  # noqa: E402
from safety_typology.train_only import fit_train_only  # noqa: E402


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def integrity():
    """Use the committed reference for every trial; never rewrite the repository."""
    manifest = verify_manifest(ROOT)
    expected = {role: manifest[role]["sha256"] for role in PUBLIC_WORKFLOW_FILES}
    endings = {}
    mutations = {}
    with TemporaryDirectory() as temp:
        root = Path(temp)
        for path in (Path(".python-version"), MANIFEST_RELATIVE_PATH):
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            (root / path).write_bytes((ROOT / path).read_bytes())
        for style in ("lf", "crlf", "mixed"):
            for role, path in PUBLIC_WORKFLOW_FILES.items():
                data = (ROOT / path).read_bytes().replace(b"\r\n", b"\n")
                require(digest(data) == expected[role], f"LF digest differs for {role}")
                if style == "crlf":
                    data = data.replace(b"\n", b"\r\n")
                elif style == "mixed":
                    data = data.replace(b"\n", b"\r\n", 1)
                (root / path).parent.mkdir(parents=True, exist_ok=True)
                (root / path).write_bytes(data)
            require(verify_manifest(root) == manifest, "line ending trial failed")
            endings[style] = "pass"
        for role, path in PUBLIC_WORKFLOW_FILES.items():
            original = (root / path).read_bytes()
            (root / path).write_bytes(original + b" ")
            try:
                verify_manifest(root)
            except ValueError as error:
                require(f"hash mismatch for {role}:" in str(error), "unexpected failure")
                mutations[role] = "detected"
            else:
                raise ValueError(f"undetected mutation for {role}")
            (root / path).write_bytes(original)
        verify_manifest(root)
    return {
        "schema": manifest["schema_version"],
        "unmodified_manifest": "pass",
        "lf_sha256": expected,
        "line_endings": endings,
        "one_byte_changes": mutations,
    }


def replay(config):
    original = json.loads((ROOT / "artifacts/public/summary.json").read_bytes())
    csv = (ROOT / "data/synthetic/survey_example.csv").read_bytes().replace(b"\r\n", b"\n")
    hashes = []
    for _ in range(2):
        regenerated = make_synthetic_survey().to_csv(index=False, lineterminator="\n").encode()
        require(regenerated == csv, "regenerated synthetic CSV differs after EOL conversion")
        frame = pd.read_csv(io.BytesIO(regenerated))
        report = analyze_with_robustness(frame, config)
        require(report == original, "regenerated aggregate report differs")
        hashes.append(digest((json.dumps(report, indent=2) + "\n").encode()))
    require(len(set(hashes)) == 1, "non-deterministic replay")
    return frame, {"runs": len(hashes), "equal_to_committed_json": True, "lf_sha256": hashes[0]}


def rejection_checks(frame, config):
    def reject(candidate, reason):
        try:
            validate_public_input(candidate, config.input_schema, config.feature_columns)
        except ValueError as exc:
            require(reason in str(exc), "wrong input rejection reason")
            return True
        raise ValueError("invalid input was accepted")

    columns = ["incident", "workplace_id", "persistent_key", "cluster_label"]
    result = {key: reject(frame.assign(**{key: 0}), "forbidden columns") for key in columns}
    for key, value, reason in [
        ("missing", np.nan, "missing values"),
        ("out_of_range", 6.0, "above the declared maximum"),
    ]:
        copy = frame.copy()
        copy.loc[copy.index[0], config.feature_columns[0]] = value
        result[key] = reject(copy, reason)
    return result


def holdout_checks(frame, config, fit):
    features = list(config.feature_columns)
    original = fit.preprocessor
    idx = fit.split.holdout.index
    require(fit.split.train.index.intersection(idx).empty, "split overlap")
    require(len(idx) == 60 and len(fit.split.train) == 180, "unexpected partition")
    tests = {}
    for name, value in [
        ("minimum", 1.0),
        ("maximum", 5.0),
        ("uniform", np.random.default_rng(42).uniform(1, 5, (len(idx), len(features)))),
    ]:
        changed = frame.copy()
        changed.loc[idx, features] = value
        validate_public_input(changed, config.input_schema, features)
        result = fit_train_only(changed, config)
        require(not result.split.holdout.equals(fit.split.holdout), "ineffective intervention")
        require(result.split.train.equals(fit.split.train), "train changed")
        require(result.candidate_metrics == fit.candidate_metrics, "candidate metrics changed")
        require(result.selected_clusters == fit.selected_clusters, "selected k changed")
        other = result.preprocessor
        for left, right in (
            (original.numeric_imputer.statistics_, other.numeric_imputer.statistics_),
            (original.scaler.mean_, other.scaler.mean_),
            (original.scaler.scale_, other.scaler.scale_),
            (fit.final_model.cluster_centers_, result.final_model.cluster_centers_),
        ):
            np.testing.assert_array_equal(left, right)
        tests[name] = "unchanged"
    return {"holdout_rows": len(idx), "train_rows": len(fit.split.train), "checks": tests}


def candidate_checks(frame, config, reference):
    # Fixed synthetic input; the seed changes the split and the K-means initialization.
    candidates = (2, 3, 4, 5, 6)
    fits = [
        fit_train_only(frame, replace(config, candidate_clusters=candidates, random_seed=seed))
        for seed in range(config.random_seed, config.random_seed + 10)
    ]
    require(fits[0].candidate_metrics[:3] == reference.candidate_metrics, "baseline mismatch")
    ranges = []
    for i, k in enumerate(candidates):
        entry = {"k": k}
        for metric in ("silhouette", "stability_ari"):
            values = [fit.candidate_metrics[i][metric] for fit in fits]
            entry[metric] = {"min": min(values), "max": max(values), "baseline": values[0]}
        ranges.append(entry)
    return {
        "seeds": [config.random_seed + i for i in range(10)],
        "selected_counts": dict(Counter(fit.selected_clusters for fit in fits)),
        "metrics": ranges,
    }


def missing_checks(fit, config):
    # Diagnostic only. Keep the public input gate strict. Introduce gaps AFTER splitting.
    train = fit.split.train.copy()
    features = list(config.feature_columns)
    require(not train[features].isna().any().any(), "expected complete synthetic train")
    base = fit.final_model.predict(fit.preprocessor.transform(train))
    results = []
    for pct in (5, 10, 20):
        scores = {"median": [], "complete_case": [], "complete_rows": [], "median_all": []}
        masked_count = train[features].size * pct // 100
        for seed in range(10):
            mask = np.zeros(train[features].size, dtype=bool)
            mask[np.random.default_rng(seed).permutation(mask.size)[:masked_count]] = True
            damaged = train.copy()
            damaged[features] = train[features].mask(mask.reshape(len(train), len(features)))
            keep = ~damaged[features].isna().any(axis=1)
            common = damaged.loc[keep]
            scores["complete_rows"].append(len(common))
            for strategy, sample in [("median", damaged), ("complete_case", common)]:
                processor = fit_preprocessor(sample, config.feature_columns, config.input_schema)
                model = KMeans(
                    n_clusters=fit.selected_clusters,
                    n_init=config.algorithm.n_init,
                    random_state=config.random_seed,
                ).fit(processor.transform(sample))
                labels = model.predict(processor.transform(common))
                ari = adjusted_rand_score(base[keep.to_numpy()], labels)
                scores[strategy].append(ari)
                if strategy == "median":
                    full_labels = model.predict(processor.transform(damaged))
                    scores["median_all"].append(adjusted_rand_score(base, full_labels))
        results.append(
            {
                "percent": pct,
                "masked_cells": masked_count,
                "complete_rows": [min(scores["complete_rows"]), max(scores["complete_rows"])],
                **{
                    key + "_ari": {
                        "mean": round(float(np.mean(scores[key])), 6),
                        "min": round(float(min(scores[key])), 6),
                        "max": round(float(max(scores[key])), 6),
                    }
                    for key in ("median", "complete_case", "median_all")
                },
            }
        )
    return {"fixed_k": fit.selected_clusters, "mask_seeds": list(range(10)), "results": results}


def main():
    config = load_pipeline_config(ROOT / "configs/public_example.json")
    checks = integrity()
    frame, baseline = replay(config)
    fit = fit_train_only(frame, config)
    result = {
        "scope": "synthetic inputs only; no historical k=6 replication",
        "runtime": {
            "python": platform.python_version(),
            "platform": platform.system(),
            **{p: version(p) for p in ("numpy", "pandas", "scikit-learn", "scipy")},
        },
        "integrity": checks,
        "baseline": baseline,
        "rejected_inputs": rejection_checks(frame, config),
        "holdout": holdout_checks(frame, config, fit),
        "extended_candidates": candidate_checks(frame, config, fit),
        "missing_stress": missing_checks(fit, config),
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
