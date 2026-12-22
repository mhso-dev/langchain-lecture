# 후반부 개편 · Claude 담당 계획 (Unit 09 · 73~78일)

기준 문서는 `docs/post-mid-reorganization.md`다. 이 문서는 Unit 09 구성 계획과 자체 감사 결과만 적는다.

## 학생 목표

Unit 09를 마친 학생은 다음 네 가지를 혼자 할 수 있다.

1. 모델 호출 하나를 `POST /api/ask` JSON API로 감싸 다른 서버가 부르게 한다.
2. 서버 간 토큰으로 호출자를 확인하고, 실패를 정해진 오류 형식과 상태 코드로 돌려준다.
3. OpenAPI 문서와 `httpx` 호출 예제를 묶어 풀스택반(호출하는 쪽)에 넘기고, 넘긴 내용이 실제 서버와 맞는지 검사한다.
4. 같은 틀 위에 영속 저장소, SSE 스트리밍, 사람 승인 재개, 대화방 소유권 검사를 올린다.

화면 개발은 Unit 09 목표에서 뺀다. 화면은 풀스택반이 만들고, LLM반은 API를 넘긴다.

## 시간표 (48h)

| 수업일 | 자료와 정규 시간 | 합계 |
|---|---|---|
| 73일 | 01 pgvector 4h, 02 PostgresSaver·Store 4h | 8h |
| 74일 | 03 FastAPI lifespan·Pydantic 5h, 03a 첫 JSON 모델 서비스 3h | 8h |
| 75일 | 04 SSE·HITL 재개 5h, 05 앞부분 3h | 8h |
| 76일 | 05 뒷부분 2h, 06 서버 간 인증·오류 계약 6h | 8h |
| 77일 | 07 OpenAPI와 `httpx` 계약 인수 8h | 8h |
| 78일 | MP-13 Text-to-SQL·SSE 백엔드와 API 인수 8h | 8h |

- 04b A2A는 부록 D 선택 심화로 옮긴다. 파일 경로는 그대로 둔다.
- 기존 06~09 화면 강의 원본은 손대지 않는다. 주관자가 Unit 12 선택 자료로 옮긴다.

## 재배치와 신규 자료

| 자료 | 처리 |
|---|---|
| index, 01, 02, 03, 04, 05 | 수업일·선수 조건·다음 강의 안내만 새 시간표에 맞춘다. 본문 설명과 실습은 보존한다. |
| 03a `03a-json-model-service` (신규) | 질문 하나를 받아 답 하나를 JSON으로 돌려주는 가장 작은 서비스. `GET /health` 포함. |
| 04b | 부록 D · 선택 심화 배지, 정규 시간표에서 제외, `/appendix-d/index.html` 안내. |
| 06 `06-service-auth-and-errors` (신규) | `MODEL_API_TOKEN` 서버 간 인증, 모델 키는 서버에만, 오류 계약, 시간 제한. |
| 07 `07-api-contract-handoff` (신규) | OpenAPI 읽기, `httpx` 클라이언트, 인수 점검표와 계약 검사. |
| MP-13 | Text-to-SQL·SSE 백엔드는 유지한다. 화면 구현 의무를 없애고 API 호출 인수로 바꾼다. 정규 8h. |
| `apps/unit-09/model_api.py`, `tests/test_model_api.py` (신규) | 세 신규 강의가 함께 쓰는 기준 서버와 테스트. `care_agent_api.py`는 그대로 둔다. |

## 선수 관계

- 03a는 03(FastAPI 앱, Pydantic 요청 모델)만 전제로 한다. DB가 필요 없다.
- 04, 05는 02(영속 체크포인터)와 03을 전제로 한다. 03a와는 독립이다.
- 06은 03a의 `/api/ask`와 05의 401·403 구분을 전제로 한다. 05는 "사용자가 누구인가", 06은 "어느 서버가 부르는가"를 다룬다.
- 07은 03a, 06을 전제로 한다. MP-13은 04, 05, 07과 Unit 08-07(Text-to-SQL)을 전제로 한다.
- 다음 단원은 Unit 10(79일~)이다. 07에서 넘긴 계약을 배포 주소에서 다시 검사한다.

## 실제 모델과 테스트 더블의 구분

- 기준 서버의 정상 경로는 실제 `ChatOpenAI` 호출이다. 모델 키(`OPENAI_API_KEY`)는 서버 환경변수로만 읽는다.
- 노트북과 테스트는 키 없이 돌도록 답변 엔진을 테스트 더블로 바꿔 끼운다. 교재에서 "테스트 더블 실행"과 "실제 모델 실행"을 따로 표시한다.
- 실제 모델 셀은 기본값이 꺼져 있다. 이번 작업에서는 외부 API를 호출하지 않았으므로 실제 모델 경로는 실행 검증하지 않았다.

## 검증 방법

1. `uv run pytest tests/test_model_api.py`
2. 신규·수정 노트북 완성본을 `nbclient`로 재실행해 출력 저장, 학생용은 출력 없이 TODO 규격 확인.
3. `scripts/check_notebook_web_sync.py --unit unit-09 --strict`, `scripts/validate_student_notebooks.py --strict`
4. `scripts/validate_slides.py --unit unit-09`, `scripts/check_schedule_budget.py` (주관자가 스크립트와 렌더 산출물을 갱신하기 전에는 실패가 예상되는 항목을 따로 적는다).
5. 셀 id 중복, HTML 코드 블록과 노트북 셀 순서, `(셀 N)` 번호, 배지·수업일·다음 강의 안내를 직접 대조한다.

자체 감사 결과는 작업 뒤 아래에 덧붙인다.

## 자체 감사 결과 (2026-12-21)

### 실행한 검사

| 검사 | 결과 |
|---|---|
| `scripts/check_schedule_budget.py` | 통과. Unit 09 = 73~78일차 48.0h/48.0h, 일차별 8.0h 표 검증, 오류 0건 |
| `scripts/validate_slides.py --unit unit-09` | 11개 덱 117장, code_symbols 28/28, errors=0, warnings=0 |
| `scripts/validate_student_notebooks.py --strict` | 통과 (unit-09 10쌍, 백지 훈련 10/10) |
| `scripts/check_notebook_web_sync.py --unit unit-09 --strict` | 웹 미수록 0, 출력 불일치 0, HTML 구조 오류 0편. 숨김 정의 참조 1건(`mp13_api`) 때문에 종료 코드 1 — 수정 전 HEAD의 MP-13 교재에 이미 있던 항목 |
| `scripts/sync_lesson_setup.py --check` | Unit 09 불일치 0 (04b 노트북의 부록 D 안내를 설치 안내 블록 뒤로 옮겨 해소). 전체 불일치 34건은 다른 단원과 `web/slides` 산출물 |
| `uv run pytest tests/test_model_api.py -q` | 26 passed (주관자 수정 뒤 현재 수치) |
| Unit 09 HTML 11편의 `href`·`src` 상대 경로 | 깨진 링크 0 |
| 노트북 20개 | 신규·MP-13 노트북 셀 id 중복 0, 학생용 출력 0, 완성본 실행 번호 순서 정상 |
| HTML 배지 ↔ 슬라이드 명세 `unit_badge`·`time_badge` | 11편 모두 일차·시수 일치 |

### 실행으로 확인한 것과 확인하지 못한 것

- 03a·06·07 완성본 노트북은 테스트 더블로 전체 실행했다. 실제 `ChatOpenAI` 경로는 외부 API 호출 금지에 따라 한 번도 실행하지 않았고, 교재에도 실모델 결과를 싣지 않았다.
- MP-13 완성본 노트북은 실제 모델을 부르는 셀이 있어 다시 실행하지 않았다. 새 Step 5 셀만 같은 준비 셀과 함께 따로 실행해 출력을 붙였다. 학생용 `TODO 8` 셀은 미구현(대기 안내 출력), 풀이 + 미완성 스타터(501로 실패 안내), 풀이 + 완성 API(통과) 세 경우를 따로 실행했다.
- 01~05, 04b 노트북은 문구만 고쳤고 다시 실행하지 않았다.

### 남긴 것과 한계

- 01~05, 04b 교재 상단의 진행 띠("1. 브라우저 DOM / 2. Fetch 스트림")는 Unit 08 교재와 같은 문구를 쓰는 공용 요소라 손대지 않았다. 화면 강의가 Unit 12로 옮겨져 이 문구는 현재 구성과 맞지 않는다.
- `app.js`의 강의 목록·제목(주관자 담당)이 바뀐 제목(단원 제목, MP-13 "API 인수")과 03a·06·07 새 강의를 반영하는지는 확인 범위 밖이다.
- MP-13 API는 `{"detail": ...}` 기본 오류 형식과 `X-User-Id` 헤더를 그대로 쓴다. 06강의 `error.code` 형식·서버 간 토큰으로 통일하는 일은 교재에서 도전 확장으로 안내했고 앱 코드는 바꾸지 않았다.
- MP-13 슬라이드의 실습 타이머(15분 × 2)는 기존 값을 유지했다. 8시간 편성에 맞춘 조정은 하지 않았다.
- 구 01~05·04b 노트북 일부의 셀 id 누락(`None`)은 수정 전부터 있던 상태다.
