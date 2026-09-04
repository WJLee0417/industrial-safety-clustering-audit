# 산업안전 설문 유형화: 감사 우선 포트폴리오

<p align="center">
  <strong>Industrial Safety Survey Typology · Audit-First Portfolio</strong>
</p>

<p align="center">
  <img alt="공개 범위: 합성 데이터" src="https://img.shields.io/badge/%EA%B3%B5%EA%B0%9C%20%EB%B2%94%EC%9C%84-%ED%95%A9%EC%84%B1%20%EB%8D%B0%EC%9D%B4%ED%84%B0-0F766E?style=flat-square" />
  <img alt="분석 원칙: 감사 우선" src="https://img.shields.io/badge/%EB%B6%84%EC%84%9D%20%EC%9B%90%EC%B9%99-%EA%B0%90%EC%82%AC%20%EC%9A%B0%EC%84%A0-2563EB?style=flat-square" />
  <img alt="모델 범위: 사고예측 아님" src="https://img.shields.io/badge/%EB%AA%A8%EB%8D%B8%20%EB%B2%94%EC%9C%84-%EC%82%AC%EA%B3%A0%EC%98%88%EC%B8%A1%20%EC%95%84%EB%8B%98-B91C1C?style=flat-square" />
</p>

> 산업안전보건 설문 특성의 내부 응답 패턴을 비지도 방식으로 유형화하고, 데이터 누수 방지,
> 강건성, 민감도, 재현성, 공개 안전성을 감사하는 프로젝트입니다.

| 🧭 분석 대상 | 🛡️ 공개 경계 | 🔬 핵심 감사 |
| --- | --- | --- |
| 구성형 설문 특성의 내부 구조 | 합성 데이터와 공개 집계 산출물만 사용 | 누수 방지 · train-only fit · 강건성 · 재현성 |

> [!IMPORTANT]
> **공개 저장소 범위:** 구성 규칙으로 만든 합성 데이터와 공개 집계 산출물만 사용합니다.

> [!CAUTION]
> **이 프로젝트는 사고예측 모델이 아닙니다.** 미래 사고·부상·사업장 위험을 예측하지 않으며,
> 근로자 점수, 사업장 순위, 규제, 보험, 채용 또는 운영 의사결정에 사용해서는 안 됩니다.

## 🧭 이 프로젝트가 하는 일과 하지 않는 일

공개 워크플로는 사고 정보가 아닌 다섯 가지 구성형 설문 특성의 내부 구조를 탐색합니다.
clean-room 재구성과 감사에 초점을 두며, 금지 필드를 거부하고 학습된 변환을
development/train 데이터에만 적합하며 집계 진단값만 보고합니다.

- 외부·미래 사고 결과 라벨과 설문 응답을 이후 결과에 연결하는 영구 종단 연결키가 없습니다.
  따라서 이 저장소에서는 지도학습 예측 평가를 할 수 없습니다.
- 실질적인 현실 유형의 존재, 결과의 일반화, 사업장 대표성, 외부 타당성을 입증하지 않습니다.
- 배포 서비스, 운영 시스템, 실시간 모니터링 또는 MLOps 기능을 주장하지 않습니다.

## 🔎 핵심 감사 질문

| 감사 질문 | 현재 공개 근거 | 경계 |
| --- | --- | --- |
| 식별자·결과·기존 라벨을 차단하는가? | [입력 검증](src/safety_typology/input_validation.py)과 테스트 | 구성형 공개 입력만 대상 |
| 학습 상태를 train 데이터에만 적합하는가? | [train-only 프로토콜](docs/TRAIN_ONLY_VALIDATION.md) | holdout은 집계 일관성 진단에만 사용 |
| 설정에 따라 분할은 어떻게 달라지는가? | [공개 감사 산출물](artifacts/public/summary.json) | 합성 데이터에만 해당 |
| 워크플로를 재현할 수 있는가? | [매니페스트](artifacts/public/reproducibility_manifest.json), [검증기](scripts/verify_reproducibility_manifest.py), CI | 공개 파일만 대상 |
| 공개 산출물은 안전한가? | [반출 검토 체크리스트](docs/PUBLIC_DISCLOSURE_REVIEW.md) | 자동화는 사람 검토를 대체하지 않음 |

## 📌 감사 결과 상태

### ✅ 검증된 기술 사실

- train-only 전처리, 후보 선택, 최종 적합은 집계 holdout 일관성 진단 전에 강제됩니다.
- 공개 산출물은 레코드 할당, 행 거리, 프로필, 식별자, 학습된 중간 행렬을 제외합니다.
- CI는 합성 입력과 공개 집계를 다시 생성하고, 허용 목록 기반 SHA-256 매니페스트를 검증합니다.

자세한 근거는 [train-only 경계](docs/TRAIN_ONLY_VALIDATION.md),
[clean-room 설계](docs/CLEANROOM_PIPELINE.md), [재현성 계약](docs/REPRODUCIBILITY_AND_INTEGRITY.md)을 참고하세요.

### 🧪 검증된 공개 집계 — 합성

현재 [집계 산출물](artifacts/public/summary.json)은 커밋된 합성 입력과
`configs/public_example.json`(시드 `20260903`)으로 생성되었습니다. 이 구성형 설정에서
train-only 내부 진단은 후보 `k=2`를 선택했고, 기록된 silhouette은 `0.614470`,
재표본 군집 분할 일치도(ARI)는 `1.000000`입니다. 같은 합성 감사에서 후보 `k=3`은
더 낮은 silhouette과 더 낮고 변동이 큰 분할 일치도 요약을 보입니다.

**해석:** 이는 구성형 예시의 내부 진단값이며 사업장에 관한 실증 결과가 아닙니다.
Adjusted Rand Index(ARI)는 **군집 분할 일치도 / 재표본 안정성 진단값일 뿐**이며,
예측 또는 위험 성능 척도가 아닙니다.

### 🕰️ 과거 주장과 현재 감사

**과거 k=6 silhouette 주장: 현재 감사에서 재현되지 않았습니다.** 합성 결과는 코드 경로와
재현성만 검증하며 과거의 실증 결과를 검증, 대체 또는 확인하지 않습니다.

## ⚖️ 강건성·민감도·결측·표본선택

사전 정의된 공개 감사는 후보 `k`, 난수 시드, 재표본 방법, 표본 비율, scaler,
군집 알고리즘, 결측 처리 방식을 바꿉니다. 민감하거나 실패한 설정도 감사 결과로 보존합니다.

| 항목 | 공개 상태 | 해석 경계 |
| --- | --- | --- |
| 후보 수 | `k=2`, `k=3` 감사 | 선택된 설정은 실제 세계의 참·최적 군집 수가 아님 |
| 시드·표본·재표본 | 합성 워크플로에서 감사 | 분석 선택에 따라 분할 일치도가 달라질 수 있음 |
| scaler·알고리즘 | Standard/robust scaling, K-means/Gaussian mixture | 합리적인 다른 설정은 다른 분할을 낼 수 있음 |
| 결측 처리 | Median-imputation 및 complete-case 경로 감사 | 합성 시나리오는 코드 경로만 시험함 |
| 표본선택 | 공개 합성 정보로 **추정 불가** | 모집단 프레임, 응답 흐름, 탈락 사유, 선택확률, 유효 가중치가 없음 |

관측된 결측 패턴만으로 실제 메커니즘이 MCAR, MAR, MNAR 중 무엇인지 판정할 수 없습니다.
위 표본선택 근거가 없으면 실제 표본선택편향의 방향이나 크기를 추정하거나 교정할 수 없습니다.

## 🧪 합성 사례 연구

**표 1. 공개 감사 설정과 산출물 경계**

| 데이터 | 방법 | 해석 범위 | 다음의 근거가 아님 |
| --- | --- | --- | --- |
| 구성형 합성 데이터 240행 | development/train-only 적합, 집계 holdout 진단, 사전 정의 강건성 감사 | 파이프라인 동작과 감사 절차 시연 | 사업장 유병률, 개인 프로필, 사고 위험, 외부 타당성 |

이 사례 연구는 개인 응답, 영구 키, 원시 설문, 행 단위 군집 할당을 노출하지 않습니다.
생성된 [요약](artifacts/public/summary.json)은 실제 조직의 사례 연구가 아닌 집계 산출물입니다.

## 🛡️ 공개 안전성과 거버넌스

자동 [공개 안전 점검](scripts/public_safety_check.py)은 차단 경로, 파일 형식, 헤더,
명백한 비밀정보를 점검하는 보조 통제입니다. 맥락 의존적인 개인정보, 기밀성, 저작권,
라이선스 또는 기타 권리 의무의 충족 여부는 판단하지 못하므로, 공개 전
[사람의 반출 검토](docs/PUBLIC_DISCLOSURE_REVIEW.md)를 완료해야 합니다.

| 필수 게이트 | 이 저장소의 상태 |
| --- | --- |
| 개인정보·반출 | 릴리스 전 사람 검토 필요 |
| 저작권·라이선스 | 소유권이 해결되기 전 공개 라이선스 없음 |
| 팀·기관 소유권 | 이 저장소에서 독립 검증하지 않음 |
| 개인 기여 | provenance 확인 없이 주장하지 않음 |

## 🔁 재현성과 실행

[매니페스트](artifacts/public/reproducibility_manifest.json)는 canonical JSON을 사용하고,
허용된 합성 입력·공개 설정·집계 요약만 해시합니다. 일치하는 매니페스트는 공개 워크플로
무결성을 보일 뿐, 과학적 타당성, 개인정보 승인, 실제 데이터 재현성을 입증하지 않습니다.

지원 Python 버전은 [`.python-version`](.python-version)에 정의되어 있으며, 정확한 직접
의존성은 `requirements.lock`에 있습니다. 아래 명령 순서는 CI와 일치합니다.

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

## 🧩 방법론·한계·기여 경계

```mermaid
flowchart LR
    A[합성 생성기] --> B[누수 방지]
    B --> C[Development / Train + Holdout 분할]
    C --> D[Train-only 전처리]
    D --> E[군집 감사]
    E --> F[집계 보고]
    F --> G[공개 안전 점검]
    G --> H[매니페스트 검증]
```

> [!NOTE]
> 위 흐름은 공개 합성 워크플로의 코드 경로를 나타냅니다. 실제 데이터 접근·반출 절차는 포함하지 않습니다.

[방법론](docs/METHODOLOGY.md)은 위협 모델과 감사 단계를, [한계](docs/LIMITATIONS.md)는
결과·연결키·식별성·결측·표본선택·외부 타당성·반출 제약을 설명합니다.

| 합성 검증으로 확인 가능한 것 | 승인된 통제 실제 데이터 접근·반출 검토가 필요한 것 |
| --- | --- |
| 스키마·금지 열 거부, train-only 적합, 코드 경로, 시드 결정성, 집계 전용 보고, 매니페스트·CI 실행 | 실증 군집 설명, 실제 결측, 표본선택, 실제 데이터 강건성, 승인된 집계 사례 연구, 실제 데이터 기반 반출물 |

통제 환경 접근을 승인받더라도 실제 행, 식별자, 원시 설문, 제한 데이터 유래 파라미터를 이 공개
저장소나 CI에 넣을 수 있는 것은 아닙니다.

과거 개인·팀·소유권 기여는 이 공개 저장소에서 **독립적으로 검증되지 않았습니다.** 이 문서는
확인 가능한 현재 clean-room 재구성과 감사 근거만을 주장하며, 과거 작업의 단독 저작권이나
재사용 권한을 주장하지 않습니다. [주장 거버넌스](docs/CLAIM_GOVERNANCE.md),
[데이터 거버넌스](docs/DATA_GOVERNANCE.md), [기여·소유권 지침](docs/CONTRIBUTION_AND_OWNERSHIP.md)을 참고하세요.

## 🗂️ 저장소 구조와 근거 색인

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

| 주장 분류 | 근거 |
| --- | --- |
| 검증된 기술 사실 | [소스](src/safety_typology/), [테스트](tests/), [CI](.github/workflows/ci.yml) |
| 검증된 공개 집계 결과 | [공개 요약](artifacts/public/summary.json), [매니페스트](artifacts/public/reproducibility_manifest.json) |
| 방법론 해석 | [방법론](docs/METHODOLOGY.md), [모델 카드](docs/MODEL_CARD.md) |
| 한계·추정 불가 질문 | [한계](docs/LIMITATIONS.md), [검증 경계](docs/VALIDATION_BOUNDARIES.md) |
| 과거 주장 | [강건성 감사](docs/ROBUSTNESS_AUDIT.md) |
