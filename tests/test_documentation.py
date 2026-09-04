from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCUMENTS = (ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md")))


def test_portfolio_documents_link_only_to_existing_repository_paths() -> None:
    link_pattern = re.compile(r"\[[^]]+\]\(([^)]+)\)")
    for document in DOCUMENTS:
        for target in link_pattern.findall(document.read_text(encoding="utf-8")):
            if "://" in target or target.startswith("#"):
                continue
            path = target.split("#", maxsplit=1)[0]
            assert (document.parent / path).exists(), f"broken link in {document.name}: {target}"


def test_readme_declares_public_scope_and_audit_boundaries() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8").lower()
    required_phrases = (
        "what this repository implements",
        "why audit?",
        "사고·부상·사업장 위험을 예측하지 않",
        "현재 감사에서 재현되지 않았습니다",
        "군집 분할 일치도",
        "synthetic result ≠ empirical industrial-safety finding",
        "사람의 반출 검토",
    )
    assert all(phrase in readme for phrase in required_phrases)

    forbidden_claims = (
        "k=6이 검증되었",
        "k=6이 확인되었",
        "최적 군집이 증명되었",
        "운영 준비 완료",
        "모든 사업장을 대표",
    )
    assert all(claim not in readme for claim in forbidden_claims)


def test_readme_reproduction_commands_and_public_artifacts_exist() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for script in (
        "scripts/generate_synthetic_data.py",
        "scripts/run_pipeline.py",
        "scripts/generate_reproducibility_manifest.py",
        "scripts/verify_reproducibility_manifest.py",
        "scripts/public_safety_check.py",
    ):
        assert script in readme
        assert (ROOT / script).is_file()
    for artifact in (
        "artifacts/public/summary.json",
        "artifacts/public/reproducibility_manifest.json",
    ):
        assert artifact in readme
        assert (ROOT / artifact).is_file()
