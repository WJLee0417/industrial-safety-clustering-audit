# 합성 데이터 스키마 계약

## 범위와 출처 경계

이 계약은 `data/synthetic/survey_example.csv`와 `make_synthetic_survey`가 반환하는 프레임에 적용됩니다.
생성기는 행 수와 난수 시드만 받습니다. 통제 실제 데이터에서 온 설문 행, 식별자, 추정 파라미터를
읽거나, 표본추출·마스킹·결합·적합·보정하지 않습니다.

`src/safety_typology/synthetic.py`의 고정 구성 규칙과 상수는 시드와 요청 행 수 외 유일한 생성 입력입니다.
이 저장소의 공개 생성기가 계약을 따르는 예시 생성 책임을 집니다. 이는 개인·팀·과거 프로젝트의
소유권에 관한 주장을 뜻하지 않습니다.

## 계약

| 열 | 자료형 | 허용 값 또는 범위 | 결측 |
| --- | --- | --- | --- |
| `sector` | string | `manufacturing` 또는 `service` | 허용 안 함 |
| `safety_climate` | float | 1.0–5.0 포함 | 허용 안 함 |
| `supervisor_support` | float | 1.0–5.0 포함 | 허용 안 함 |
| `hazard_awareness` | float | 1.0–5.0 포함 | 허용 안 함 |
| `training_access` | float | 1.0–5.0 포함 | 허용 안 함 |
| `participation` | float | 1.0–5.0 포함 | 허용 안 함 |

열은 표에 적힌 순서로 나타나야 합니다. 기본 난수 시드는 `20260903`이며, 별도 구성형 예시에는
명시적으로 기록한 다른 정수 시드를 사용할 수 있습니다. 시드는 이 구성형 생성을 재현하게 할 뿐,
실제 데이터 파라미터가 아닙니다.

## 금지 열

데이터셋에는 `id`, `identifier`, `workplace_id`, `respondent_id`, `employee_id`, `record_id`,
`cluster_label`, `incident`, `accident`, `injury`, `outcome`, `raw_survey`, `raw_response`를 비롯한
식별자나 제한·행 단위 필드가 있으면 안 됩니다.

`validate_synthetic_schema`와 테스트는 열 순서, 자료형, 값 범위, 결측 정책, 금지 필드를 강제합니다.
공개 파이프라인은 별도로 금지된 분석 입력을 거부합니다.
