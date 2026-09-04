# 공개 워크플로 재현성과 무결성

## 재현 가능한 공개 범위

지원 워크플로는 생성된 합성 입력, 공개 설정, 공개 집계 요약에 한정됩니다. 명령 순서는 다음과 같습니다.

```powershell
python scripts/generate_synthetic_data.py
python scripts/run_pipeline.py
python scripts/generate_reproducibility_manifest.py
python scripts/verify_reproducibility_manifest.py
```

인터프리터 버전은 `.python-version`을 출처로 하며, `pyproject.toml`은 같은 minor 버전을 제한하고
CI는 해당 버전 파일을 사용합니다. 정확한 직접 Python 의존성은 `requirements.lock`에 있습니다.

## 결정적 매니페스트 계약

`artifacts/public/reproducibility_manifest.json`은 스키마 버전, Python 런타임 버전, 선언된 난수 시드,
다음 저장소 상대 경로의 SHA-256 값만 담는 canonical JSON입니다.

- `data/synthetic/survey_example.csv`
- `configs/public_example.json`
- `artifacts/public/summary.json`

검증기는 허용 목록 밖 경로, 절대 경로, 상위 경로 이동, symlink, 스키마 변경, 해시 불일치,
실제 데이터 메타데이터, 변동 타임스탬프·실행 식별자, `artifacts/public`의 추가 생성 파일을 거부합니다.
저장소의 `.gitkeep` scaffold는 무시합니다. 실제 데이터 경로, 데이터 유래 파라미터, 식별자,
제한 데이터 수, 제한 데이터 메타데이터를 해시하거나 기록하지 않습니다.

## 해석 경계

반복 실행에서 해시가 일치한다는 것은 이 구성형 공개 워크플로가 동일한 합성 입력, 설정, 집계 산출물을
재현했다는 뜻뿐입니다. 외부 타당성, 사고예측 성능, 실제 데이터 재현성, 반출 안전성을 확립하지 않습니다.
실제 데이터 작업에는 별도 승인 통제 환경과 사람의 반출 검토가 계속 필요합니다.
