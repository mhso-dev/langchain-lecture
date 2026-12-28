# Wave 4 수정 보고서 — 저자 결정 3건 반영

- 작성일: 2026-12-28
- 기준 커밋: `d48b3f39` (규칙·인수인계 문서 반영분, 커밋됨)
- 본문 수정분: 작업 트리에 있음, **미커밋**
- 지시서: `docs/gemini-handoff-style-difficulty-improvements.md` §10

## 1. 요약

저자 결정 3건을 교재 본문·학생용 앱·검사기에 반영했습니다. 검증 스크립트 4종이 전 단원에서 통과했고, 내부 회귀 테스트 158개도 그대로 통과합니다. 사이드바의 10-03 제목 한 줄(`web/assets/js/app.js:208`)은 수정 금지 파일이라 옛 문구로 남아 있습니다.

| 결정 | 반영 결과 | 잔여 |
|---|---|---|
| ① 실습용 공유 DB 정본은 `hk-toss-pgvector` | "실습 PC에 떠 있는 DB"는 `hk-toss-pgvector`, Compose 명세·Compose 환경은 `care-pgvector-db`로 구분 표기 | 없음(워커 판정 기준) |
| ② 대역 모델 전면 금지(내부 테스트 제외) | 본편 3강, 도전본 13편, 학생용 앱 5개, DayPilot·Care 본판 기본값을 실모델로 전환 | 별책(`web/practice-book/post/`)은 범위 밖 |
| ③ Unit 15 pytest 발췌에 `assert` 금지 | 15-06·15-11의 단언 줄을 실제 실행 출력과 해설로 교체 | 없음 |

변경 규모는 생성물을 빼고 89개 파일(+2,032 / −2,218), 슬라이드 렌더 결과와 내려받기 묶음을 포함하면 179개 파일입니다.

## 2. 결정 ① 컨테이너 이름

두 이름은 서로 다른 컨테이너입니다. `hk-toss-pgvector`는 읽기 가이드의 `docker run`으로 만들어 Unit 11~15·부록·별책이 쓰는 공유 DB이고, `care-pgvector-db`는 `deploy/unit-10/docker-compose.yml`이 Unit 14 배포 실습에서 만드는 컨테이너입니다. 둘 다 `127.0.0.1:15432`를 쓰므로 동시에 뜨지 않습니다. 이름을 하나로 합치지 않고 쓰임새를 나눴습니다.

| 위치 | 수정 내용 |
|---|---|
| 부록 A-13 (웹, 슬라이드 명세) | 로컬 실습 DB를 `care-pgvector-db`라 부르던 곳을 `hk-toss-pgvector`로 |
| 14-03 (완성본·학생본, 웹, 슬라이드 명세) | 4절 "실행 중인 로컬 DB 실측"을 지금 `15432`에 떠 있는 DB 기준으로 표기. Compose YAML의 `container_name`은 유지 |
| 14-04 (완성본·학생본, 웹) | 사전 지식 줄의 컨테이너 표기 정리 |
| 14-06 (완성본·학생본·도전본, 웹) | EC2 Compose 환경의 `docker exec care-pgvector-db …`는 유지, 로컬 공유 DB에서는 이름이 다르다는 안내 추가 |
| `web/post-mid/unit-13/index.html` | `docker compose … up -d db` 한 줄 안내를 `docker start hk-toss-pgvector`(최초 생성은 읽기 가이드 링크)로 교체. Care Agent 이중 모드 소개도 실모델 기본값에 맞춤 |
| `scripts/doctor.py` | 점유 컨테이너 안내의 옛 단원 번호를 현재 번호로 수정(로직 변경 없음) |
| `README.md`, `web/post-mid/reading-guide.html` | 포트 표에서 두 이름을 구분 표기 |

노트북은 마크다운과 코드 주석 한 줄만 바뀌어 재실행하지 않았고 저장 출력은 그대로입니다. `web/practice-book/postgres/evidence/*.json`은 수집 증거라 손대지 않았습니다.

## 3. 결정 ② 대역 모델 제거

### 3-1. 본편 (완성본 재실행)

| 강의 | 수정 내용 | 재실행 저장 출력 |
|---|---|---|
| 09-02 | 3절의 `ToolFakeChatModel` 3턴 대본 리허설을 없애고, 두 번째 주문 `ORD-102`를 실모델 정상·버그 에이전트에 연달아 돌려 궤적과 장부를 함께 확인하는 반복 점검 절로 재작성. 학습 목표 4번, 핵심 요약, 학생본 TODO 4 교체 | 정상: 전표 1장·잔액 75,000원 / 버그: 전표 2장·잔액 50,000원. 궤적은 둘 다 `['lookup_order', 'issue_refund']` |
| 10-03 | 2절과 백지 훈련의 대본 모델을 없애고 실모델에 `save_limit` 도구와 `interrupt_on` 연결. 강의 제목을 "03. Deep Agents 파일 수정 결재(HITL)와 승인·거절 재개 점검"으로 변경하고 웹·단원 인덱스·슬라이드·10-02 예고·읽기 가이드·`docs/curriculum.md` 통일 | 승인 전 0건 → 승인 후 1건(`[80000]`), 백지 훈련 거절 후 0건 |
| 12-05b | `fake_reflector` 배선 리허설을 실모델 어댑터 1회 호출로 교체. 전체 재실행 | VAL 0.00→1.00, 평가 호출 20회, SHIP. `application/json` 최상위 10개 키 유지 |

세 강의 모두 학생본·도전본·웹·슬라이드 명세를 저장 출력에 맞췄습니다.

### 3-2. 도전본 13편

도전본은 저장 출력을 두지 않는 관례를 유지했고, TODO를 채운 사본을 실모델로 실행해 확인했습니다.

| 도전본 | 수정 내용 |
|---|---|
| 07-02, 08-06, 08-07, 08-08, 08-09, 09-01c | `langchain_lecture.fakes` 임포트와 대본·규칙 모델 셀을 실모델 실행으로 교체 |
| 09-02 | 1절의 `scripted` 대본을 실모델 4개 시나리오 감사로 교체 |
| 09-06 | 핑퐁 대본 모델 대신 실모델 2인 데스크에 `recursion_limit=3`을 걸어 중단 관찰 |
| 10-03 | `ScriptedChatModel`·`RuleChatModel`을 실모델과 조건부 인터럽트 점검으로 교체 |
| 12-04 | `RuleChatModel` 감사를 실모델 에이전트 + PostgreSQL 격리 스키마로 교체 |
| 12-04b | 고정 고객 대사를 실모델 고객 시뮬레이터로 교체. 점검 기준이 "한 페르소나 이상 적발"로 바뀜 |
| 12-05b | 예비 탐색도 실모델 사용 |
| 14-04 | `TinyScriptedModel`을 완성본과 같은 실모델 경로로 교체 |

13-04 도전본은 앱 안내 문구만 고쳤습니다.

### 3-3. 학생용 앱과 서술

| 대상 | 수정 내용 |
|---|---|
| `apps/unit-07/04_handoff_desk_chatbot.py`, `apps/unit-09/care_agent_api_lite.py`, `apps/unit-10b/01_deep_agent_streamlit_studio.py`, `apps/unit-11/01_multiturn_sim_and_gepa_studio.py`, `apps/mini-projects/mp13_sales_hitl_console_app.py` | `RuleChatModel` 데모 모드를 없애고 실모델(`gpt-6-luna`) 전용으로. 키가 없으면 안내와 함께 실패. 각 앱을 띄워 실모델 요청 1회씩 확인 |
| `apps/unit-09/care_agent_api.py`, `apps/daypilot/…/planner_agent.py`, `apps/daypilot/docker-compose.yml`·`README.md`·`AGENTS.md`·SPEC-001 | 기본 모드를 실모델로. 내부 테스트용 명시적 주입 경로는 유지 |
| 15-04, 15-11, 15-12, Unit 15 index (웹·슬라이드 명세) | "deterministic 기본값", "`GenericFakeChatModel` 기반 $0 테스트" 완료 관문 등을 실모델 기준으로 수정 |
| 그림 4장 | `focus-u10b-03-…`, `mermaid-u10b-03-…`, `anim-u10-pytest-smoke-suite.svg`, `focus-u12-11-daypilot-architecture-focus.svg`의 대본 모델·`$0` 문구 교체 |
| 내려받기 표 | 강의가 더는 쓰지 않는 `fakes.py` 행 제거(18개 페이지) |

### 3-4. 검사기

`scripts/check_notebook_web_sync.py`에 Unit 02~15 완성본·학생본·도전본 코드 셀의 대역 모델 패턴 검사를 추가했습니다. `--strict`에서 발견 시 실패하며 현재 0건입니다.

## 4. 결정 ③ Unit 15의 `assert`

| 위치 | 수정 내용 |
|---|---|
| 15-06 (웹, 슬라이드 명세) | pytest 발췌의 단언 줄을, 같은 요청을 실행해 값을 `print`하는 코드와 실제 출력·해설로 교체 |
| 15-11 (웹, 슬라이드 명세) | 소유권·동시 승인 단언을 실제 실행 출력과 해설로 교체 |
| 15-02, 15-06 | 에이전트의 테스트 변조 사례에서 `assert …` 식 인용을 풀어 씀 |

실제 실행으로 얻은 값: 헤더 없음·공백 헤더 `401`·`401`, 타인 승인 건 `403`, 동시 승인 6건 `[200, 409, 409, 409, 409, 409]`, 1분 겹침 `[('blk-1', 1)]`.

## 5. 검증 결과

| 검사 | 결과 |
|---|---|
| `check_notebook_web_sync.py --unit unit-07 … unit-15 --strict` | 9개 단원 모두 exit 0 (대역 모델 셀 0) |
| `validate_slides.py --strict` (전체) | 221덱 2,492장, 오류 0·경고 0 |
| `validate_student_notebooks.py --strict` | 통과 |
| `check_schedule_budget.py` | 통과 (600.0h 유지) |
| `sync_lesson_setup.py --check` | 불일치 0 |
| `inject_lesson_downloads.py` | 오류 0 |
| `CARE_AGENT_MODE=deterministic pytest tests apps/daypilot/backend/tests` | 158 통과 |
| 대역 모델 이름·`fakes` 참조 grep (노트북·웹·슬라이드 명세·앱) | 0건 |
| Unit 15 웹의 `assert` 코드 줄 grep | 0건 |
| 보호 항목 (`style.css`, `app.js`, `pyproject.toml`, `uv.lock`, `tests/`, DayPilot 테스트, 별책, 배지 문자열) | 변경 없음 |

위 표는 워커 종료 뒤 조율자가 직접 실행한 결과입니다.

## 6. 남은 것

| 항목 | 상태 |
|---|---|
| `web/assets/js/app.js:208` 사이드바 제목 | 옛 제목("…$0 결정론적 테스팅") 그대로. 수정 금지 파일이라 저자 허락 필요 |
| 내부 테스트 실행 방식 | Care 본판 기본값이 실모델이 되어, 내부 회귀 테스트는 `CARE_AGENT_MODE=deterministic`을 명시해야 통과. 명시하지 않으면 `test_pii_masking_and_indirect_injection_sanitizer`가 지연 한도(P95 9.62초, 한도 3.5초)로 실패 |
| 12-04b 도전본 기준 | 실모델이 "규칙 우회형" 고객을 스스로 거절해 점검 기준이 약해짐. 문장 검토 필요 |
| 도전본의 `assert`·`soft_check` | 자가검증용으로 기존부터 있었고 유지됨. `soft_check` 사용 도전본 31편 → 32편. 본편·학생본·웹은 0건 |
| 별책 `web/practice-book/post/` unit-07·09·10b | 대역 사용 유지(범위 밖). 그래서 `src/langchain_lecture/fakes.py`도 유지 |
| 새로 쓴 본문의 문체 | 조율자가 전체를 통독하지 않음. 15-06 교체 발췌와 09-06 도전본 일부만 확인 |
| 커밋 | 본문 수정분 미커밋 |

## 7. 작업 방식

| 워커 | 모델 | 담당 |
|---|---|---|
| A | Gemini Carbon | 09-02, 09-06 도전본 |
| B | Gemini Carbon | 10-03, 그림 2장, 제목 통일 |
| C | Opus 5.6 | 12-05b, 12-04·12-04b·14-04 도전본 |
| D | GPT Astra | 학생용 앱, DayPilot, Unit 15 `assert`, 검사기, 도전본 6편(후속) |
| E | Gemini Neon | 컨테이너 이름 |
| 조율자 | Fable | 규칙 문서 반영, 슬라이드 렌더, 내려받기 묶음, 전체 검증 |

집필 PC의 15432 포트에는 `care-pgvector-db`가 떠 있는 상태 그대로이며, 작업 중 컨테이너를 켜고 끄지 않았습니다.

## 8. 변경 파일 (생성물 제외 89개)

- 앱·설정 12: `apps/daypilot/`(AGENTS.md, README.md, planner_agent.py, docker-compose.yml, SPEC-001 spec.md), `apps/mini-projects/mp13_…py`, `apps/unit-07/04_…py`, `apps/unit-09/care_agent_api.py`, `care_agent_api_lite.py`, `apps/unit-10b/01_…py`, `apps/unit-11/01_…py`, `README.md`
- 스크립트 2: `scripts/check_notebook_web_sync.py`, `scripts/doctor.py`
- 완성본 노트북 7: unit-09/02, unit-10/02·03, unit-12/05b, unit-14/03·04·06
- 학생본 노트북 7: 위와 같은 강의
- 도전본 노트북 15: unit-07/02, unit-08/06·07·08·09, unit-09/01c·02·06, unit-10/03, unit-12/04·04b·05b, unit-13/04, unit-14/04·06
- 웹 본문 30: 부록 A-13, 읽기 가이드, unit-07(1), unit-08(4), unit-09(3), unit-10(4), unit-12(3), unit-13(4), unit-14(3), unit-15(6)
- 그림 4: `web/assets/images/`의 SVG
- 슬라이드 명세 11: 부록 13, unit-09/02, unit-10/02·03·index, unit-12/05b, unit-14/03, unit-15/02·06·11·index
- 문서 1: `docs/curriculum.md`

생성물: `web/slides/` 11개, `web/assets/downloads/` 79개.
