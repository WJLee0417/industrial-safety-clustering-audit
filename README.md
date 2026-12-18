<h1 align="center">산업안전 설문 군집분석 재현성 검증</h1>

<p align="center">
  <a href="#데이터-누수-방지">검증 설계</a>　·　<a href="#군집-수-비교">군집 지표</a>　·　<a href="#추가-검증">추가 실험</a>　·　<a href="#실행과-검증">실행 방법</a>
</p>

**평가용 데이터를 바꿔도 학습한 모델은 그대로일까? 표본을 다시 뽑아도 같은 군집이 나올까?**

제조업·서비스업 사업장의 안전 특성을 비교한 설문 분석을 돌아보며, 데이터 누수와 군집 분할의 안정성을 점검했습니다. 공개 합성 데이터 240행으로 검증 절차를 두 번 실행해 저장소에 기록된 집계 결과와 대조했습니다.

- **2025.05 ~ 2025.06**　대학 기계학습 팀 프로젝트 · 4명 · 설문 항목 간 상관관계 분석, 주성분 분석(PCA), 군집별 특성 비교
- **2026.09**　후속 검증 · 학습 데이터 분리, 군집 수 선택, 분석 조건에 따른 결과 변화 점검

`Python 3.12`　`pandas`　`NumPy`　`scikit-learn`　`pytest`　`GitHub Actions`

[![합성 입력 240행을 학습 180행과 보류 60행으로 나눕니다. 학습을 마친 뒤 고정한 모델만 보류 데이터에 적용합니다.](docs/images/pipeline.svg)](docs/TRAIN_ONLY_VALIDATION.md)

## 데이터 누수 방지

### 구현 범위 · What this repository implements

학습 전에 합성 데이터 240행을 분리했습니다. 안전 분위기, 관리자 지원, 위험 인식, 교육 접근성, 참여도 등 5개 특성을 사용했습니다.

| 단계 | 설계와 검증 방법 |
| --- | --- |
| 입력 검사 | 식별자, 행을 연결하는 고정 키, 사고 결과, 기존 군집 라벨에 해당하는 금지 열을 발견하면 실행을 중단합니다. |
| 학습 180행 | 결측값을 대체할 중앙값과 스케일링 계수를 학습 데이터에서만 계산합니다. 같은 범위에서 군집 수를 선택하고 최종 모델을 학습합니다. |
| 보류 60행 | 고정한 전처리기와 모델을 적용해 군집별 할당 비율을 확인합니다. 이 결과로 군집 수나 모델을 조정하지 않습니다. |
| 공개 결과 | 분석 설정과 집계 지표만 기록합니다. 행별 군집 번호, 거리, 식별자와 중간 행렬은 제외합니다. |

**보류 데이터만 바꿔도 학습 결과가 달라질까?** 보류 60행의 특성값 300개를 모두 1로 바꾸거나, 모두 5로 바꾸거나, 1~5 사이 난수로 교체해 세 번 다시 학습했습니다. 세 경우 모두 학습 데이터의 중앙값·평균·척도, 후보별 지표, 선택한 군집 수, 군집 중심이 원래 결과와 일치했습니다.

사고 결과, 사업장 ID, 영구 연결 키, 기존 군집 라벨을 각각 추가한 경우와 결측값·범위 초과값을 각각 넣은 경우도 확인했습니다. 입력 검사는 **6가지 잘못된 입력을 모두 차단**했습니다.

[입력 검사 코드](src/safety_typology/input_validation.py) · [학습 분리 코드](src/safety_typology/train_only.py) · [회귀 테스트](tests/test_train_only_validation.py) · [추가 검증 기록](docs/validation-results.json)

## 군집 수 비교

[![합성 학습 데이터에서 k=2, 3, 4의 실루엣과 재표본 ARI를 비교했습니다. k=2의 실루엣은 0.614470, ARI는 1.000000입니다.](docs/images/metrics.svg)](artifacts/public/summary.json)

기본 설정의 후보 2·3·4개 중에서 **군집 2개**를 선택했습니다. 학습 데이터의 실루엣 점수를 먼저 비교하고, 동점일 때 재표본 ARI를 사용합니다.

- **실루엣**　각 표본이 같은 군집 안의 표본과 얼마나 가깝고 다른 군집과 얼마나 떨어져 있는지 요약합니다.
- **재표본 ARI**　학습 데이터의 80%를 다시 뽑는 과정을 8회 반복해 기준 결과와의 군집 분할 일치도를 측정합니다.

<details>
<summary><b>후보별 수치와 보류 데이터 결과</b></summary>

| 군집 수 | 실루엣 | 재표본 ARI |
| ---: | ---: | ---: |
| 2 | 0.614470 | 1.000000 |
| 3 | 0.364205 | 0.699708 |
| 4 | 0.172986 | 0.660373 |

고정한 모델을 보류 데이터 60행에 적용했을 때 두 군집에 각각 33행(55%)과 27행(45%)이 배정됐습니다. 이 비율은 보류 데이터가 각 군집에 어떻게 나뉘었는지 보여줍니다.

</details>

[공개 집계 결과](artifacts/public/summary.json) · [실험 설정](configs/public_example.json) · [모델 카드](docs/MODEL_CARD.md)

## 추가 검증

### 군집 수를 6개까지 늘려도 선택이 유지될까?

합성 입력 240행은 그대로 두고, 후보를 `k=2`부터 `k=6`까지 늘렸습니다. 분할과 K-means 초기화에 쓰는 시드를 `20260903`부터 `20260912`까지 바꿨을 때 **10회 모두 `k=2`를 선택**했습니다.

| 군집 수 | 실루엣 최솟값 ~ 최댓값 | 재표본 ARI 최솟값 ~ 최댓값 |
| ---: | ---: | ---: |
| 2 | 0.6017 ~ 0.6242 | 1.0000 ~ 1.0000 |
| 3 | 0.3642 ~ 0.4010 | 0.6929 ~ 0.9257 |
| 4 | 0.1697 ~ 0.1883 | 0.6203 ~ 0.8657 |
| 5 | 0.1687 ~ 0.1888 | 0.5814 ~ 0.7867 |
| 6 | 0.1685 ~ 0.1854 | 0.5639 ~ 0.7375 |

[합성 데이터 생성기](src/safety_typology/synthetic.py)는 처음부터 두 가지 응답 패턴에 잡음을 더합니다. 따라서 이 결과는 구성한 두 패턴이 시드를 바꿔도 구분됐다는 근거입니다. 실제 사업장의 유형 수는 이 실험으로 알 수 없습니다.

### 결측값이 늘어나면 얼마나 달라질까?

기본 입력은 결측값을 허용하지 않습니다. 결측 처리의 영향을 따로 보기 위해 **입력 검사를 거친 학습 데이터** 180행 × 5개 특성에만 무작위로 결측값을 넣었습니다. 군집 수는 2개로 고정하고 결측 비율별로 10회씩, 총 30회 실험했습니다.

| 결측 비율 | 가린 값 수 | 결측 행 제외 후 남은 행 | 중앙값 대체 후 전체 180행의 평균 ARI |
| ---: | ---: | ---: | ---: |
| 5% | 45 | 138 ~ 141 | 1.0000 |
| 10% | 90 | 101 ~ 112 | 0.9956 |
| 20% | 180 | 53 ~ 64 | 0.9800 |

결측이 없는 행만 비교하면 중앙값 대체와 결측 행 제외 모두 원래 분할과의 평균 ARI가 1.0000이었습니다. 하지만 결측률 20%에서 행을 제외하면 **학습 표본의 29~36%만 남았습니다.** 일치도를 해석할 때 비교에 남은 표본 수도 함께 확인해야 합니다.

<details>
<summary><b>기본 설정의 강건성 실험 22회 재실행 결과</b></summary>

군집 수를 2개와 3개로 고정하고 각각 11회 실행했습니다. 난수 시드, 표본 비율, 추출 방식, 스케일링, 알고리즘, 결측값 처리 방식을 바꿔 실루엣 점수의 변화를 비교했습니다.

| 군집 수 | 실행 수 | 실루엣 평균 | 최솟값 ~ 최댓값 |
| ---: | ---: | ---: | ---: |
| 2 | 11 | 0.6122 | 0.6067 ~ 0.6145 |
| 3 | 11 | 0.3761 | 0.3638 ~ 0.4059 |

기본 설정의 22개 실행은 모두 완료됐고, 집계 결과가 기존 기록과 일치했습니다. 이 실험의 입력에는 결측이 없으므로 결측 처리 비교는 위의 별도 실험에서 진행했습니다.

[강건성 검증 방법](docs/ROBUSTNESS_AUDIT.md) · [구현 코드](src/safety_typology/robustness.py) · [기본 실행 집계](artifacts/public/summary.json)

</details>

[확장 검증 스크립트](scripts/run_extended_validation.py) · [시드별 범위와 결측 실험 집계](docs/validation-results.json)

## 기존 연구 재검토 · Why audit?

**기존 설문 분석에서 보고한 `k=6` 실루엣 점수는 현재 감사에서 재현되지 않았습니다.** 따라서 해당 수치를 프로젝트 성과에서 제외했습니다.

추가 실험에서 합성 데이터의 `k=6`도 계산했습니다. 기존 설문과 입력이 달라 과거 점수의 재현 여부나 원래 연구의 타당성을 이 수치로 판단할 수 없습니다.

> **Synthetic result ≠ empirical industrial-safety finding**
>
> 이 프로젝트는 사고·부상·사업장 위험을 예측하지 않습니다. 공개 지표는 합성 데이터에서 관찰한 군집의 분리도와 안정성을 설명합니다.

실제 설문과 응답자별 결과는 공개하지 않습니다. 자료를 새로 공개하기 전에는 [사람의 반출 검토](docs/PUBLIC_DISCLOSURE_REVIEW.md)가 필요합니다.

[기존 결과 처리 기준](docs/CLAIM_GOVERNANCE.md) · [재구성 범위](docs/REPRODUCTION_SCOPE.md) · [데이터 관리](docs/DATA_GOVERNANCE.md) · [분석의 한계](docs/LIMITATIONS.md)

## 실행과 검증

[기준 코드 321a8f6](https://github.com/WJLee0417/industrial-safety-clustering-audit/commit/321a8f65b41164095bf330914049df02c27a089b)에 줄바꿈 처리를 적용한 로컬 사본에서 재검증했습니다. 실행 환경은 Windows, Python 3.12.16, [고정 의존성](requirements.lock)입니다.

| 검사 | 확인한 결과 |
| --- | --- |
| 기준값 대조 | 같은 v2 매니페스트로 합성 데이터 생성과 분석 전후 모두 통과 |
| 줄바꿈 호환성 | 합성 CSV·설정 JSON·집계 JSON을 LF, CRLF, 혼합 형식으로 각각 바꿔도 모두 통과 |
| 실제 변경 감지 | 세 파일에 공백 1바이트를 각각 추가했을 때 3건 모두 거부 |
| 분석 재실행 | 2회 모두 합성 CSV 내용과 전체 집계 JSON이 저장소 기록과 일치 |
| 자동 검사 | pytest **55개 통과** · Ruff 통과 · 자동 공개 안전 점검 통과 |

### 줄바꿈에 따라 달라지던 SHA-256

기존 매니페스트는 CRLF로 저장된 파일의 해시를 기록했습니다. Git에서 LF로 내려받은 세 파일은 값이 같아도 바이트가 달라 검증에 실패했습니다.

새 파일은 LF로 저장합니다. 검증기는 **해시 계산 시 CRLF만 LF로 변환**합니다. 단독 CR은 거부하고 공백이나 마지막 줄바꿈이 달라지면 변경으로 감지합니다. CI는 분석 전후에 같은 기준값을 사용하며 실행 중에 기준값을 다시 만들지 않습니다.

[검증 기록](docs/validation-results.json) · [매니페스트](artifacts/public/reproducibility_manifest.json) · [검증 규칙](docs/REPRODUCIBILITY_AND_INTEGRITY.md) · [회귀 테스트](tests/test_reproducibility.py)

<details>
<summary><b>저장된 파일을 유지하면서 검증하기 · PowerShell</b></summary>

저장소 루트에서 실행합니다. 확장 검증은 임시 사본에서 줄바꿈과 변경 감지를 시험하고, 합성 데이터 실험 결과를 JSON으로 출력합니다.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.lock
$env:PYTHONPATH = "src"
.\.venv\Scripts\python scripts/verify_reproducibility_manifest.py
.\.venv\Scripts\python scripts/run_extended_validation.py
```

</details>

<details>
<summary><b>합성 입력과 집계를 다시 생성해 기준값과 비교하기 · PowerShell</b></summary>

아래 단계는 합성 CSV와 집계 JSON을 다시 씁니다. 위 환경을 준비한 별도 작업 사본에서 실행하고, 각 단계가 실패하면 실행을 멈추고 차이를 확인합니다.

```powershell
.\.venv\Scripts\python scripts/verify_reproducibility_manifest.py
.\.venv\Scripts\python scripts/generate_synthetic_data.py
.\.venv\Scripts\python scripts/run_pipeline.py
.\.venv\Scripts\python scripts/verify_reproducibility_manifest.py
.\.venv\Scripts\python scripts/public_safety_check.py
.\.venv\Scripts\python -m pytest
.\.venv\Scripts\python -m ruff check .
```

`scripts/generate_reproducibility_manifest.py`는 검토를 거쳐 기준값을 의도적으로 갱신할 때만 사용합니다. [CI 설정](.github/workflows/ci.yml)은 Ubuntu와 Windows에서 같은 순서로 검사하도록 구성했습니다.

</details>
