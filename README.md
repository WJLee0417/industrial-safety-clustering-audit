# Industrial Safety Clustering Audit

> 기존 산업안전 설문 군집분석을 clean-room 환경에서 재구성하고, 데이터 누수·train-only fit·강건성·민감도·재현성을 검증한 데이터 분석 감사 프로젝트입니다.

`Python 3.12` · `Pandas / NumPy` · `scikit-learn` · `pytest` · `GitHub Actions`

| Goal | 기존 군집분석 Claim의 재현 가능 범위를 감사 |
| --- | --- |
| Audit focus | Leakage prevention · Train-only fit · Robustness · Reproducibility |
| Public data | Synthetic input + aggregate-only public artifacts |
| **Key finding** | **과거 k=6 silhouette Claim은 현재 audit에서 재현되지 않음** |

> [!IMPORTANT]
> 공개 저장소는 구성형 합성 데이터와 공개 가능한 집계 산출물만 사용합니다. 이 프로젝트는 사고·부상·사업장 위험을 예측하지 않으며, 실제 사업장의 외부 타당성이나 현실적 군집 존재를 주장하지 않습니다.

## 📌 Project Overview

| 항목 | 내용 |
| --- | --- |
| Project type | Data Analysis / Clustering Audit |
| Domain | 산업안전보건 설문 특성 |
| Problem | 기존 군집분석 결과의 재현성·안정성·해석 범위를 재점검 |
| Core approach | Clean-room reconstruction + train-only validation + robustness audit |
| Public boundary | Synthetic data and aggregate-only artifacts |
| Portfolio outcome | 재현되지 않은 과거 k=6 Claim을 현재 주장 범위에서 제외 |

## 🛠 Tech Stack

| Category | Technology | Repository usage |
| --- | --- | --- |
| Language | Python 3.12 | 감사 파이프라인과 자동화 실행 환경 |
| Data | Pandas / NumPy | 합성 데이터 생성과 데이터 처리 |
| ML | scikit-learn | 전처리, K-means·Gaussian mixture 군집, silhouette·ARI 내부 진단 |
| Testing | pytest | 누수 차단, pipeline invariant, 재현성 검증 |
| Code quality | Ruff | 정적 품질 점검 |
| CI | GitHub Actions | 공개 합성 워크플로 재생성·검증 |
| Configuration | JSON | 스키마·시드·후보 수·감사 설정 관리 |
| Reproducibility | SHA-256 manifest | 공개 입력·설정·집계 산출물 무결성 검증 |

## 🎯 Why This Project? — Why Audit?

과거 분석에는 `k=6` silhouette Claim이 있었습니다. 하지만 그 결과를 유지하기보다, 독립적인 재현성·누수 방지·분석 선택 민감도를 다시 확인할 필요가 있었습니다.

```text
Historical k=6 silhouette Claim
            ↓
Clean-room reconstruction
            ↓
Train-only · robustness · sensitivity · reproducibility audit
            ↓
Not reproduced
            ↓
Excluded from current Portfolio claims
```

> **감사 결과: 과거 k=6 silhouette Claim은 현재 감사에서 재현되지 않았습니다.** 결과를 방어하기 위해 분석을 조정한 것이 아니라, 재현 실패를 확인한 뒤 Claim을 수정했습니다.

## 🔨 What This Repository Implements

### Leakage-safe input validation

사고·결과 변수, 식별자, 영구 연결키, 기존 군집 라벨을 입력 단계에서 fail-closed로 거부합니다. 이를 통해 공개 분석 경로에 결과 정보나 식별자가 들어오는 것을 막습니다.

### Train-only clustering workflow

대치, scaling, 후보 수 선택, 최종 적합의 학습 상태는 development/train 분할에만 적합합니다. Holdout은 고정된 절차의 집계 일관성 진단에만 사용됩니다.

### Robustness and sensitivity audit

후보 `k`, 시드, 재표본, 표본 비율, scaler, 알고리즘, 결측 처리에 따른 군집 분할 변화를 집계 수준에서 기록합니다. 민감하거나 실패한 설정도 감사 결과로 보존합니다.

### Aggregate-only public reporting

공개 산출물은 방법 메타데이터와 집계 진단값만 포함합니다. 레코드 단위 군집 할당, 거리, 프로필, 식별자, 중간 행렬은 반환하거나 저장하지 않습니다.

### Synthetic clean-room and reproducibility verification

합성 생성기는 실제 설문 행·식별자·제한 데이터에서 추정한 파라미터를 사용하지 않습니다. 공개 합성 입력·설정·집계 요약은 SHA-256 매니페스트와 CI에서 다시 생성·검증됩니다.

## 🏗 Pipeline

```mermaid
flowchart LR
    A[Synthetic Data] --> B[Input Validation]
    B --> C[Development / Train + Holdout]
    C --> D[Train-only Preprocessing]
    D --> E[Candidate-k Clustering Audit]
    E --> F[Robustness / Sensitivity]
    F --> G[Aggregate Reporting]
    G --> H[Manifest + Public Safety + CI Verification]
```

다이어그램은 공개 합성 워크플로를 나타냅니다. 실제 데이터 접근·반출 절차는 이 파이프라인의 범위가 아닙니다.

## 💡 Key Technical Decisions

| Decision | Engineering judgment |
| --- | --- |
| **Train-only preprocessing** | holdout이 imputation·scaling·후보 선택·최종 모델에 영향을 주지 못하도록 학습 상태를 train에만 제한했습니다. |
| **Holdout 역할 제한** | holdout을 지도학습 test score처럼 쓰지 않고, 이미 고정된 절차의 집계 일관성 진단으로만 사용했습니다. |
| **Silhouette / ARI 경계** | silhouette은 내부 분리도이고, ARI는 재표본 군집 분할 일치도입니다. 어느 지표도 실제 유형의 존재나 예측 성능을 입증하지 않습니다. |
| **Historical k=6 Claim** | 현재 감사에서 재현되지 않은 과거 결과를 현재 포트폴리오 Claim으로 유지하지 않았습니다. |
| **Manifest verification** | 난수 시드만으로는 충분하지 않으므로 공개 입력·설정·집계 산출물의 SHA-256을 함께 검증합니다. |

근거: [train-only 프로토콜](docs/TRAIN_ONLY_VALIDATION.md) · [모델 카드](docs/MODEL_CARD.md) · [재현성 계약](docs/REPRODUCIBILITY_AND_INTEGRITY.md)

## 📊 Audit Results

### Verified Engineering Facts

- 금지 필드 검증, train-only 적합, 집계 전용 보고, 합성 입력 생성, 매니페스트 검증은 소스와 테스트로 확인됩니다.
- CI는 잠긴 의존성을 설치한 뒤 합성 생성, 파이프라인, 매니페스트, 공개 안전 점검, pytest, Ruff를 실행합니다.
- 공개 출력은 방법 메타데이터와 집계 진단값으로 제한되며 행 단위 할당을 저장하지 않습니다.

### Synthetic Reference Run

커밋된 합성 설정에서 `k=2`는 `k=3`보다 높은 내부 진단값을 기록했습니다. 상세 수치와 설정은 [공개 집계 요약](artifacts/public/summary.json)과 [설정 파일](configs/public_example.json)에서 확인할 수 있습니다.

> **Synthetic result ≠ empirical industrial-safety finding.** 이 결과는 구성형 데이터에서의 파이프라인 실행·내부 진단을 보여 줄 뿐, 실제 사업장의 군집 구조·사고 위험·유병률을 의미하지 않습니다.

### Historical Claim Audit

| Historical | Audit | Finding | Portfolio decision |
| --- | --- | --- | --- |
| k=6 clustering / silhouette | Clean-room reconstruction | **Not reproduced** | 현재 실증 Claim에서 제외 |

## 🔁 Reproducibility

Python 버전은 [`.python-version`](.python-version), 정확한 의존성은 `requirements.lock`에 고정되어 있습니다. 아래 순서는 CI와 같은 공개 워크플로를 실행합니다.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.lock
$env:PYTHONPATH = "src"
.\.venv\Scripts\python scripts/generate_synthetic_data.py
.\.venv\Scripts\python scripts/run_pipeline.py
.\.venv\Scripts\python scripts/generate_reproducibility_manifest.py
.\.venv\Scripts\python scripts/verify_reproducibility_manifest.py
.\.venv\Scripts\python scripts/public_safety_check.py
.\.venv\Scripts\python -m pytest
.\.venv\Scripts\python -m ruff check .
```

매니페스트 일치는 공개 워크플로 무결성을 보일 뿐, 과학적 타당성·개인정보 승인·실제 데이터 재현성을 입증하지 않습니다.

## ⚠️ Limitations

- 공개 워크플로는 합성 데이터 기반이며 실제 사업장 실증 결과가 아닙니다.
- 외부·미래 사고 결과 라벨과 종단 연결키가 없어 사고예측 성능을 평가하지 않습니다.
- silhouette·ARI는 내부 군집 진단값이며 현실적 유형의 존재를 증명하지 않습니다.
- 실제 모집단 대표성, 표본선택편향, 외부 타당성은 주장하지 않습니다.

세부 경계는 [한계](docs/LIMITATIONS.md), [검증 경계](docs/VALIDATION_BOUNDARIES.md), [데이터 거버넌스](docs/DATA_GOVERNANCE.md)를 참고하세요. 공개 전에는 [사람의 반출 검토](docs/PUBLIC_DISCLOSURE_REVIEW.md)가 필요합니다.

## 📂 Repository Structure

```text
src/                    validation / fitting / clustering / reporting / reproducibility
tests/                  pipeline, leakage boundary, robustness, documentation tests
configs/                reproducible audit configuration
scripts/                executable public audit workflow
artifacts/public/       aggregate-only summary and reproducibility manifest
docs/                   methodology, limitations, governance boundaries
.github/workflows/      CI reproduction workflow
```

## 📚 Evidence & Documentation

| Claim | Evidence |
| --- | --- |
| Leakage prevention | [source](src/safety_typology/input_validation.py) + [tests](tests/test_train_only_validation.py) |
| Train-only validation | [source](src/safety_typology/train_only.py) + [protocol](docs/TRAIN_ONLY_VALIDATION.md) |
| Robustness audit | [source](src/safety_typology/robustness.py) + [artifact](artifacts/public/summary.json) |
| Reproducibility | [manifest](artifacts/public/reproducibility_manifest.json) + [CI](.github/workflows/ci.yml) |
| Public scope and limitations | [governance](docs/DATA_GOVERNANCE.md) + [limitations](docs/LIMITATIONS.md) |
