# Industrial Safety Clustering Audit

<p align="center">
  <strong>산업안전 설문 군집분석을 clean-room 방식으로 재구성하고, 누수·강건성·재현성을 감사한 프로젝트</strong>
</p>

<p align="center">
  <img alt="공개 범위: 합성 데이터" src="https://img.shields.io/badge/%EA%B3%B5%EA%B0%9C%20%EB%B2%94%EC%9C%84-%ED%95%A9%EC%84%B1%20%EB%8D%B0%EC%9D%B4%ED%84%B0-0F766E?style=flat-square" />
  <img alt="분석 원칙: 감사 우선" src="https://img.shields.io/badge/%EB%B6%84%EC%84%9D%20%EC%9B%90%EC%B9%99-%EA%B0%90%EC%82%AC%20%EC%9A%B0%EC%84%A0-2563EB?style=flat-square" />
  <img alt="모델 범위: 사고예측 아님" src="https://img.shields.io/badge/%EB%AA%A8%EB%8D%B8%20%EB%B2%94%EC%9C%84-%EC%82%AC%EA%B3%A0%EC%98%88%EC%B8%A1%20%EC%95%84%EB%8B%98-B91C1C?style=flat-square" />
</p>

> 공개 저장소는 구성형 합성 데이터와 공개 가능한 집계 산출물만 사용합니다. 이 프로젝트는 사고·부상·사업장 위험을 예측하지 않으며, 실제 사업장의 외부 타당성이나 현실적 군집 존재를 주장하지 않습니다.

## Overview

이 저장소는 기존 산업안전 설문 군집분석의 결과를 그대로 재현하지 않습니다. 제한 데이터와 과거 구현을 재사용하지 않는 clean-room 워크플로를 만들고, 현재 공개 가능한 근거로 어디까지 주장할 수 있는지를 다시 점검하는 분석 감사 프로젝트입니다.

## Why Audit?

과거 분석에는 `k=6` silhouette 주장이 있었습니다. 독립적인 재현성, 데이터 누수 방지, 분석 선택 민감도를 다시 확인하기 위해 합성 데이터 기반 clean-room 재구성, train-only 검증, 강건성·민감도 감사, 매니페스트 재현성 검증을 수행했습니다.

> **감사 결과:** 과거 k=6 silhouette 주장은 현재 감사에서 재현되지 않았습니다. 결과를 방어하기보다, 재현되지 않은 결과를 현재 포트폴리오와 실증 주장 범위에서 제외합니다.

## What This Repository Implements

| 신뢰성 문제 | 저장소 구현 |
| --- | --- |
| 금지 입력의 유입 | 사고·결과 변수, 식별자, 영구 연결키, 기존 군집 라벨을 fail-closed로 거부하는 [입력 검증](src/safety_typology/input_validation.py) |
| Holdout 누수 | 대치, scaling, 후보 선택, 최종 적합을 development/train 분할에만 수행하는 [train-only 경계](src/safety_typology/train_only.py) |
| 단일 설정 의존 | 후보 수, 시드, 재표본, 표본 비율, scaler, 알고리즘, 결측 처리의 [강건성·민감도 감사](src/safety_typology/robustness.py) |
| 행 단위 공개 위험 | 레코드 할당·거리·프로필·중간 행렬을 제외하는 [집계 전용 보고](src/safety_typology/reporting.py) |
| 제한 데이터 재사용 | 실제 행·식별자·추정 파라미터를 받지 않는 [합성 생성기와 스키마 계약](src/safety_typology/synthetic.py) |
| 재현성 드리프트 | 공개 입력·설정·집계 요약만 검증하는 [SHA-256 매니페스트](src/safety_typology/reproducibility.py)와 [CI](.github/workflows/ci.yml) |

## Pipeline

```mermaid
flowchart LR
    A[합성 생성기] --> B[입력 검증 / 누수 차단]
    B --> C[Development / Train + Holdout]
    C --> D[Train-only 전처리]
    D --> E[군집 감사]
    E --> F[집계 보고]
    F --> G[매니페스트 검증]
    G --> H[공개 안전 점검]
    H --> I[CI 테스트 / Ruff]
```

공개 합성 워크플로의 코드 경로만 요약한 그림이며, 실제 데이터 접근·반출 절차는 포함하지 않습니다.

## Key Technical Decisions

| 결정 | 이유 | 근거 |
| --- | --- | --- |
| **Train-only preprocessing** | holdout이 imputation·scaling·후보 선택·최종 모델에 영향을 주지 못하게 함 | [프로토콜](docs/TRAIN_ONLY_VALIDATION.md), [테스트](tests/test_train_only_validation.py) |
| **Holdout 역할 제한** | holdout은 지도학습 점수가 아니라 고정 절차의 집계 일관성 진단에만 사용 | [파이프라인](src/safety_typology/pipeline.py) |
| **Silhouette·ARI 해석 제한** | silhouette은 내부 분리도, ARI는 재표본 군집 분할 일치도이며 현실 유형·예측 성능의 증거가 아님 | [모델 카드](docs/MODEL_CARD.md) |
| **k=6 주장 철회** | 현재 감사에서 재현되지 않은 과거 결과를 유지하지 않음 | [공개 감사 산출물](artifacts/public/summary.json) |
| **합성 clean-room과 매니페스트** | 제한 데이터를 공개하지 않고도 코드 경로와 공개 산출물 무결성을 검증 | [재현성 계약](docs/REPRODUCIBILITY_AND_INTEGRITY.md) |

## Audit Results

### Verified Engineering Facts

- 금지 필드 검증, train-only 적합, 집계 전용 보고, 합성 입력 생성, 매니페스트 검증은 소스와 테스트로 확인됩니다.
- CI는 잠긴 의존성을 설치한 뒤 합성 생성, 파이프라인, 매니페스트, 공개 안전 점검, pytest, Ruff를 실행합니다.
- 공개 출력은 방법 메타데이터와 집계 진단값으로 제한되며 행 단위 할당을 저장하지 않습니다.

### Synthetic Reference Run

커밋된 설정에서 합성 참조 실행은 `k=2`를 후보 `k=3`보다 선택했습니다. 정확한 내부 진단값은 [공개 집계 요약](artifacts/public/summary.json)에서 확인할 수 있습니다.

> **Synthetic result ≠ empirical industrial-safety finding.** 이 결과는 구성형 데이터에서의 코드 경로와 내부 진단을 보여 줄 뿐 실제 사업장의 군집 구조·사고 위험·유병률을 의미하지 않습니다.

### Historical k=6 Claim

| 과거 주장 | 현재 감사 | 포트폴리오 결정 |
| --- | --- | --- |
| k=6 silhouette | **재현되지 않음** | 현재 실증 주장과 결과 요약에서 제외 |

## Tech Stack

| 기술 | 저장소에서의 역할 |
| --- | --- |
| Python 3.12 | 감사 파이프라인과 자동화 실행 환경 |
| NumPy / Pandas | 합성 데이터 생성과 데이터 처리 |
| scikit-learn | 전처리, K-means·Gaussian mixture 군집, 내부 진단 |
| pytest | 경계 조건, 파이프라인 불변식, 재현성 검증 |
| Ruff | 정적 품질 점검 |
| GitHub Actions | 공개 합성 워크플로 CI |
| JSON 설정 + SHA-256 매니페스트 | 감사 설정 관리와 공개 산출물 무결성 검증 |

## Reproducibility / Quick Start

Python 버전은 [`.python-version`](.python-version), 정확한 의존성은 `requirements.lock`에 고정되어 있습니다. 아래 순서는 CI와 동일한 공개 워크플로를 실행합니다.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.lock
.\.venv\Scripts\python scripts/generate_synthetic_data.py
.\.venv\Scripts\python scripts/run_pipeline.py
.\.venv\Scripts\python scripts/generate_reproducibility_manifest.py
.\.venv\Scripts\python scripts/verify_reproducibility_manifest.py
.\.venv\Scripts\python scripts/public_safety_check.py
.\.venv\Scripts\python -m pytest
.\.venv\Scripts\python -m ruff check .
```

매니페스트 일치는 공개 워크플로 무결성을 보일 뿐 과학적 타당성, 개인정보 승인, 실제 데이터 재현성을 입증하지 않습니다.

## Limitations

- 공개 워크플로는 합성 데이터 기반이며 실제 사업장 분석 결과가 아닙니다.
- 외부·미래 사고 결과 라벨과 영구 종단 연결키가 없어 사고예측 평가는 할 수 없습니다.
- 군집 내부 지표는 현실적 유형의 존재나 산업적 유효성을 단독으로 증명하지 않습니다.
- 모집단 대표성, 실제 표본선택편향, 외부 타당성은 이 공개 저장소에서 추정하거나 주장할 수 없습니다.

결측, 표본선택, 실제 데이터 접근·반출, 소유권·기여 provenance의 세부 경계는 [한계](docs/LIMITATIONS.md), [검증 경계](docs/VALIDATION_BOUNDARIES.md), [데이터 거버넌스](docs/DATA_GOVERNANCE.md)를 참고하세요. 공개 전에는 [사람의 반출 검토](docs/PUBLIC_DISCLOSURE_REVIEW.md)가 필요합니다.

## Repository Structure

```text
configs/                 공개 스키마와 감사 설정
data/synthetic/          구성형 공개 입력만 포함
src/safety_typology/     검증·적합·군집·보고·재현성 모듈
scripts/                 생성·파이프라인·안전·매니페스트 명령
artifacts/public/        집계 요약과 재현성 매니페스트
tests/                   합성 전용 동작·문서 테스트
docs/                    방법·거버넌스·경계·한계 문서
.github/workflows/       공개 합성 워크플로 CI
```

## Evidence & Documentation

| README Claim | 추적 가능한 근거 |
| --- | --- |
| 누수 차단과 train-only fit | [입력 검증](src/safety_typology/input_validation.py) · [train-only 테스트](tests/test_train_only_validation.py) |
| 강건성·민감도 감사 | [감사 구현](src/safety_typology/robustness.py) · [감사 테스트](tests/test_robustness_audit.py) |
| 합성 참조 실행 | [설정](configs/public_example.json) · [공개 집계](artifacts/public/summary.json) |
| 재현성과 산출물 무결성 | [매니페스트](artifacts/public/reproducibility_manifest.json) · [검증기](scripts/verify_reproducibility_manifest.py) |
| 공개 범위와 주장 거버넌스 | [데이터 거버넌스](docs/DATA_GOVERNANCE.md) · [주장 거버넌스](docs/CLAIM_GOVERNANCE.md) |
