# V13 프런티어 Tier 1-A (Option A) — 독립 전수 QA 게이트 보고서

- **검수 대상**: V13 Option A 패키지 6종 — `W0`, `PRE1-U03`(`03-12b` LangExtract), `PRE2-U05`(`05-05b` `Send` · `05-07b` Functional API), `POST1-U08-U09`(`08-12c` 핸드오프·Swarm · `09-04b` A2A), `POST2-U11`(`11-04b` openevals 멀티턴 시뮬레이션 · `11-05b` GEPA)
- **검수 범위**: 웹 교재 `172`페이지 전부 · 노트북 `145`개 전부 · 한국어 SVG `26`종 · `apps/` 실행 앱 `24`개(Streamlit `19` + FastAPI·FastMCP·A2A 서버 `4` + DayPilot `1`) · 백엔드 테스트 · 배포 게이트 · README/커리큘럼/집필 계획 문서
- **검수 일자**: 2026-11-30 KST (로컬 실측)
- **검수 방식**: 저장소 감사기(`scripts/check_notebook_web_sync.py --strict`)를 돌리고, 이와 별도로 감사기와 다른 로직으로 새로 작성한 교차 검증 스크립트로 한 번 더 확인했습니다. 교차 검증 항목은 `COURSE_NAV`·`data-page`·내부 링크·`footer ⊂ main`, 전 파이썬 코드 블록 Raw-Exact, `.nb-output-pre` Raw-Exact, `셀 N`/`Cell N`/`In [N]` 라벨, 단원 시수 배지 합계입니다. 스크립트는 세션 스크래치 경로(저장소 밖)에서 실행했습니다.

---

## 0. 최종 판정

| 등급 | 게이트 진입 시 발견 | QA 중 수정 | **잔여** |
|---|---:|---:|---:|
| **P0** (실행 불가 · 데이터 손상 · 오답 교재) | 0 | 0 | **0** |
| **P1** (불변식 위반 · 학생 혼란을 직접 유발하는 수치/구조 오류) | 3 | 3 | **0** |
| **P2** (정합성·품질 결함, 학습에는 지장이 적음) | 4 | 4 | **0** |

### ✅ 판정: **PASS** — `P0: 0 / P1: 0 / P2: 0`

- `check_notebook_web_sync.py --strict` 종료 코드 **0**
- 독립 교차 검증 전 항목 **0건**: 코드 블록 **1,356/1,356**, 출력 블록 **1,205/1,205**, 라벨 불일치 **0**, `In [N]` 불일치 **0**
- Streamlit 앱 **19/19** `AppTest` 통과, 신규 앱 4종 상호작용 시나리오 예외 **0**
- A2A 서버 인프로세스 왕복 통과, `pytest` **18 passed**, 배포 게이트 **`DEPLOY_ALLOW`**
- 의존성 안정: `mcp 1.30.0` · `protobuf 7.36.2` · `torch` **0**

---

## 1. V13 신규 산출물 요약

### 1-1. Tier 1-A 신규 강의 7편 (단원 총 시수 불변)

| 강의 | 배지 | 핵심 API | 코드 셀 (최장 / 평균) | 실행 | `.code-hl` | 연결 앱 |
|---|---|---|---|---|---:|---|
| `03-12b` 근거 문자 구간까지 검수하는 정보 추출: LangExtract | 2시간 | `langextract` 정렬기 · `char_interval` · ✅/⚠️/❌ 3분류 · fixture 저장 | 7 (34 / 25.9) | 7/7 · 오류 0 · stderr 0 | 18 | `apps/unit-03/02_langextract_span_highlighter.py` |
| `05-05b` `Send`로 구현하는 동적 병렬 분기(Map-Reduce) | 2시간 | `Send` · 리듀서 취합 | 10 (35 / 19.5) | 10/10 · 0 · 0 | 14 | — |
| `05-07b` Functional API(`@entrypoint` · `@task`)와 내구 실행 | 2시간 | `@entrypoint` · `@task` · `RetryPolicy` · 같은 `thread_id` 재개 | 7 (36 / 28.1) | 7/7 · 0 · 0 | 13 | — |
| `08-12c` 멀티에이전트 핸드오프와 Swarm 제어권 이양 | 3시간 | `create_handoff_tool` · `create_swarm` · `active_agent` | 15 (30 / 20.1) | 15/15 · 0 · 0 | 19 | `apps/unit-08/04_handoff_desk_chatbot.py` |
| `09-04b` 팀 경계를 넘는 위임: A2A 원격 에이전트 호출 | 3시간 | `A2ACardResolver` · `ClientFactory(...).create(card)` · `send_message` · 장애 3종 주입 | 11 (29 / 17.3) | 11/11 · 0 · 0 | 15 | `apps/unit-09/a2a_shipping_server.py` · `02_a2a_agent_directory.py` |
| `11-04b` AgentEvals 멀티턴 사용자 시뮬레이션과 페르소나 회귀 검증 | 3시간 | `run_multiturn_simulation` · `create_llm_simulated_user` · `stopping_condition` | 13 (29 / 22.8) | 13/13 · 0 · 0 | 30 | `apps/unit-11/01_multiturn_sim_and_gepa_studio.py` |
| `11-05b` 평가에서 자동 개선으로: GEPA 프롬프트 최적화와 Holdout 판정 | 3시간 | `gepa.optimize_anything` · `max_metric_calls` · TRAIN/VAL/HOLDOUT · SHIP/HOLD | 12 (36 / 20.2) | 12/12 · 0 · 0 | 25 | (위와 같은 스튜디오, 탭 2) |

신규 노트북 7개의 코드 셀은 모두 50줄 상한 안이고, 실제 LLM 셀에 하드 `assert`가 없습니다(`soft_check` 사용).

### 1-2. 신규 실행 앱 5종

| 앱 | 종류 | 검증 |
|---|---|---|
| `apps/unit-03/02_langextract_span_highlighter.py` | Streamlit | `AppTest` PASS · 약관 2종 라디오 전환(fixture 재생 $0) 예외 0 |
| `apps/unit-08/04_handoff_desk_chatbot.py` | Streamlit | `AppTest` PASS · 프리셋 턴 1→2→3 클릭 후 말풍선 6개, `🛒 일반 주문` ↔ `💳 환불·결제` 데스크 배지 모두 표시, 예외 0 |
| `apps/unit-09/02_a2a_agent_directory.py` | Streamlit | `AppTest` PASS · 인프로세스 위임 → `Artifact` 성공 배너, `⚡ 서버 장애 시뮬레이션` 토글 → 빨간 배너 2개, 앱 계속 동작 |
| `apps/unit-09/a2a_shipping_server.py` | A2A 서버(FastAPI) | 5-2절 인프로세스 `ASGITransport` 왕복 |
| `apps/unit-11/01_multiturn_sim_and_gepa_studio.py` | Streamlit | `AppTest` PASS · `$0 결정론 리플레이`를 페르소나 3종 × 봇 2종 = 6조합 모두 실행, 예외 0 |

---

## 2. QA 중 발견 · 수정 내역 (전부 RESOLVED)

| ID | 등급 | 위치 | 결함 | 조치 | 재검증 |
|---|---|---|---|---|---|
| **P1-01** | P1 | `README.md` (24곳), `docs/curriculum.md` (2곳), `docs/post-mid-textbook-plan.md` §4 | V12.2 수치가 그대로였습니다: `총 165페이지`·`단원 162편`·`노트북 138개(82+56)`·`실행 앱 19개(Streamlit 15 · 서버 3)`·전반부 `89페이지`·후반부 `75페이지`. README의 `apps/` 트리와 실행 명령에도 V13 신규 앱 5종이 빠져 있었습니다 | 실측값으로 동기화했습니다: **172페이지(단원 169 + 홈/가이드 3)** · **노트북 145(85+60)** · **SVG 26(13+13)** · **실행 앱 24(Streamlit 19 · FastAPI·FastMCP·A2A 서버 4 · DayPilot 1)**. README에는 `unit-11/` 트리 항목과 신규 Streamlit 4종 실행 명령, A2A 서버 실행 명령(`3-B`)을 넣었고, 집필 계획 §4 총계표는 V13 기준으로 다시 썼습니다 | 구 수치 패턴(`165`·`162편`·`138개`·`19개`·`Streamlit 15`·`서버 3`) 재검색 결과 잔존 **0건** |
| **P1-02** | P1 | `web/pre-mid/reading-guide.html` · `web/post-mid/reading-guide.html` | 로드맵 표에 `05-05b`·`05-07b`(전반부)와 `11-04b`·`11-05b`(후반부) 행이 없었습니다. 단원 제목도 `Unit 05 … 14강`(실측 16강), `Unit 11 … 9강`(실측 11강)으로 남아 있었습니다 | 4개 행을 해당 위치(05 다음 05b, 07 다음 07b, 04 다음 04b, 05 다음 05b)에 노트북·앱 경로와 함께 추가했습니다. 제목은 `16강`·`11강`으로 고쳤습니다 | 가이드 링크 커버리지: 전반부 **91/91**, 후반부 **78/78** 페이지 |
| **P1-03** | P1 | `web/pre-mid/unit-03·05/index.html`, `web/post-mid/unit-09·11/index.html` 배지 | 노트북 범위 배지에 신규 노트북이 빠져 있었습니다(`unit-03 … 04b · 13b …`에 `12b` 없음, `unit-05/01~13`, `unit-09/01~09`, `unit-11/01~08`). U09 시수 배지도 `9강 세분화 로드맵`이어서 본문 `총 10강`과 달랐습니다 | `01~16 + 04b · 12b · 13b · 13c · 14b (21개)`, `01~13 + 05b · 07b (15개)`, `01~09 + 04b (10개)`, `01~08 + 04b · 05b (10개)`, `10강 세분화 로드맵`으로 고쳤습니다 | 배지 노트북 수 = 디스크 노트북 수 (21/15/10/10) |
| **P2-01** | P2 | `web/post-mid/unit-11/04b·05b` + 기존 `web/pre-mid/unit-05/08~13`, `unit-06/01~10` (총 18페이지) | `Cell N` 라벨이 0부터 셌습니다(노트북 1-based 셀 순번보다 1 작음, 374개). 같은 단원의 `11-04`는 1부터 세서 V13 신규 2편이 이웃 강의와 어긋났고, 코퍼스 표준(V12 P2-04: `Cell N`은 1부터)과도 달랐습니다 | `<pre>` 밖의 `Cell N`을 모두 `N+1`로 고쳤습니다. 본문 상호 참조 3곳(`05-09` "자연어 테스트(Cell 12)", `05-12` "아래 Cell 15", `06-01` "Span 트리(Cell 17)")도 함께 고쳤고, 가리키는 블록 머리말과 일치하는지 확인했습니다 | 라벨 불일치 **201 → 0** · 라벨 체계 `In` 52 / `셀`(1-based) 49 / `Cell`(1-based) 42페이지 |
| **P2-02** | P2 | `notebooks/unit-04/01`, `unit-05/01·02·04` | `execution_count`가 비어 있거나(`None`) 부분 재실행으로 순서가 섞여(`…7, 6, 7, 10, 8`) HTML `In [N]` 라벨 20개와 달랐습니다(V12.1 부록에 기존 상태로 기록된 항목) | HTML 라벨이 코드 셀 순번과 정확히 같은 것을 먼저 확인했습니다. 그다음 노트북 `execution_count`(와 `execute_result.execution_count`)를 1..n 순번으로 다시 매겼습니다. 소스·출력은 바꾸지 않았습니다 | `In [N]` ≠ `execution_count` **20 → 0** · `nbformat.validate` **145/145** |
| **P2-03** | P2 | `web/post-mid/unit-11/04b`, `05b` | V13 신규 강의 7편 중 이 2편에만 `.output-note`(🔍 출력 결과 읽기)가 하나도 없었습니다. 회귀 성적표·배포 게이트·GEPA 탐색 로그처럼 해석이 필요한 출력이 설명 없이 다음 코드로 넘어갔습니다(`docs/html-authoring-guide.md` §6 위반) | 각 4개씩 추가했습니다. `04b`는 조기 종료 · 페르소나 × 평가자 성적표 · 가짜 가상 고객과 `ValueError` 함정 · 배포 게이트(`advisory_live_pass 0/0`의 의미), `05b`는 채점기 단위 테스트 · seed 기준선 0.00 · 탐색 로그(0.0→3.0, 20회 > 18) · 후보 비교·HOLDOUT 필요성입니다. 모든 수치는 저장된 노트북 출력에서 그대로 인용했습니다 | 감사기 ③ HTML 구조 오류 **0/172** |
| **P2-04** | P2 | `docs/curriculum.md` 주제 표 (U03 · U05 · U08 · U09 · U11) | 공식 커리큘럼에 V13 신규 주제 7개(LangExtract · `Send` · Functional API · 핸드오프/Swarm · A2A · 멀티턴 시뮬레이션 · GEPA)가 하나도 언급되지 않았습니다 | 시수를 바꾸지 않고 해당 주제 행 설명 끝에 `(12b강)`·`(05b강)`·`(07b강)`·`(12c강)`·`(04b강)`·`(04b강)`·`(05b강)` 실습 내용을 덧붙였습니다. "확인 필요 항목" 총계 문단에 V13 요약을 추가했습니다 | 주제 행 시수 합계 = 단원 시수 (88 / 56 / 104 / 40 / 40, 변경 없음) |

---

## 3. 체크리스트 1 — 전 코퍼스 동기화 · 셀 길이 · 숨김 참조 · HTML 구조 · Live-Assert

### 3-1. 저장소 감사기 (`uv run python scripts/check_notebook_web_sync.py --strict`, 최종 실행)

```text
🔎 노트북 ↔ 웹 동기화 감사 · 범위=ALL · 노트북 145개
  ① 셀 길이   : >50줄 코드 0 · ≥60줄 0(데이터형 0 · 혼합형 0) · ≥100줄 0 · >50줄 마크다운 0
  ② 정합성   : 짝 페이지 143편 · 웹 미수록 ≥50줄 셀 0 · 숨김 정의 참조 0 · 빈 출력 블록 0 · 출력 불일치 0 · 노트북 없음 0
               HTML 미수록 셀 줄 합계 1351 · 그중 HTML 코드가 참조하는 숨김 셀 줄 0
  ③ HTML 구조: 172편 점검 · 오류 페이지 0편
  ④ 하드 assert: 실제 LLM 셀 0개 · assert 0개
STRICT_EXIT=0
```

### 3-2. 독립 교차 검증 (감사기와 별개 로직)

| 항목 | 결과 |
|---|---|
| HTML 페이지 수 | **172** (`index` 1 + `reading-guide` 2 + 단원 `index` 13 + 레슨 156) |
| `web/assets/js/app.js` `COURSE_NAV` 경로 | **172개 · 중복 0** → 없는 경로 **0** / 고아 페이지 **0** · 그룹 라벨 `(N강)` 13개 = 디스크 페이지 수 · `node --check` 통과 |
| `<body data-page>` ↔ 실제 경로 | 불일치 **0** / 172 |
| 내부 `href`·`src` 링크 (코드 블록 제외) | 깨진 링크 **0** / 172페이지 |
| `<footer class="lesson-footer" id="lesson-footer">` ⊂ `<main>` | 위반 **0** / 172 |
| 전 파이썬 코드 블록 Raw-Exact (`Python ·` 머리말 직후 `<pre>`, 143 짝 페이지) | **1,356 / 1,356** |
| 전 `.nb-output-pre` Raw-Exact (stdout + `display_data` 텍스트, 끝 줄바꿈만 정규화) | **1,205 / 1,205** |
| `셀 N`·`Cell N` 라벨 ↔ 노트북 1-based 셀 순번 | 불일치 **0** (QA 전 201) |
| `In [N]` ↔ `execution_count` | 불일치 **0** (QA 전 20) |
| 노트북 저장 stderr 잡음(`429`·`ScriptRunContext`·Warning·Traceback)·`error` 출력 | **0** |
| `.code-hl` 팝오버 | **1,561**개 · `data-tip` 누락·빈 값 **0** |
| `nbformat.validate` | **145 / 145** |
| 코드 셀 통계 | **1,483**개 · 평균 `20.8`줄 · 최장 `50`줄 · `>45`줄 20개 · `>40`줄 63개 |

> 측정 메모: 처음 독립 검사기를 돌렸을 때 코드 블록이 `1,356/1,431`로 나왔습니다. 원인은 검사기 버그였습니다. 콜아웃 안의 머리말 없는 예시 `<pre>`가 앞 코드 머리말을 물려받았습니다. "머리말 바로 다음 `<pre>`"만 코드로 세도록 고친 뒤 1,356/1,356이 되었습니다. 출력 블록의 초기 차이도 같은 종류였습니다. `execute_result`(HTML은 의도적으로 생략)와 tqdm `display_data`(`0it [00:00, ?it/s]`, HTML은 Jupyter처럼 별도 줄로 표기)를 비교 규칙에 반영하자 차이가 0이 되었습니다. 교재 결함이 아니었습니다.

---

## 4. 체크리스트 2 — 시수 · 개수 불변식

### 4-1. 단원별 레슨 `badge-time` 합계 (단원 `index.html` 제외)

| 구간 | 단원 | 레슨 수 | 배지 합계 | 단원 시수 | V13 변화 | 판정 |
|---|---|---:|---:|---:|---|---|
| Part A | U01 | 15 | **56h** (+ 과정 B 선택 심화 12·13강 14h 별도, 합 70h) | 56h | — | ✅ |
| | U02 | 13 | **48h** | 48h | — | ✅ |
| | U03 | 21 | **88h** | 88h | `12b` +2h (Part 3 23→25h · Part 4 35→33h) | ✅ |
| | U04 | 11 | **64h** | 64h | — | ✅ |
| | U05 | 15 | **56h** | 56h | `05b`·`07b` 각 +2h (Part 2 `11`·`12`·`13` 조정) | ✅ |
| | U06 | 10 | **24h** | 24h | — | ✅ |
| | **소계** | **85** | **336h** | 336h | | ✅ |
| Part B | U07 | 6 | **24h** | 24h | — | ✅ |
| | U08 | 22 | **104h** | 104h | `12c` +3h | ✅ |
| | U09 | 10 | **40h** | 40h | `04b` +3h (Part B 03~05 + 04b = 18h) | ✅ |
| | U10 | 8 | **48h** | 48h | — | ✅ |
| | U10B | 3 | **8h** | 8h | — | ✅ |
| | U11 | 10 | **40h** | 40h | `04b`·`05b` 각 +3h | ✅ |
| | **소계** | **59** | **264h** | 264h | | ✅ |
| 특강 | U12 | 12 | **24h** | 24h (특강 32h에 포함) | — | ✅ |

**정규 600h** (`336h + 264h`) + 중간 프로젝트 `80h` + 최종 프로젝트 `248h` + 특강·현장실습 `32h` = **총 960h** ✅

추가 확인:
- U03 단원 도입 Part 시수 **12 + 18 + 25 + 33 = 88h**, U09 Part A/B/C **8 + 18 + 14 = 40h**가 각 레슨 배지 합과 같습니다.
- 단원 `index.html` 로드맵 표의 레슨별 `(Nh)`·`N시간` 27곳이 레슨 배지와 모두 같습니다.

### 4-2. 페이지 · 노트북 · SVG · 앱 개수 (실측)

| 항목 | 실측 | 내역 |
|---|---:|---|
| HTML 페이지 | **172** | 전반부 91 (도입 6 + 레슨 85) · 후반부 정규 65 (도입 6 + 레슨 59) · U12 13 · 홈/가이드 3 → 단원+레슨 **169편** |
| 노트북 | **145** | 전반부 85 (U01 15 · U02 13 · U03 21 · U04 11 · U05 15 · U06 10) + 후반부 60 (U07 7 · U08 22 · U09 10 · U10 8 · U10B 3 · U11 10) |
| 한국어 SVG (`web/assets/images/*.svg`) | **26** | 전반부 13 (U01 3 · U02 3 · U03 3 · U04 1 · U05 1 · U06 2) + 후반부 13 (U07 1 · U08 6 · U09 1 · U10 1 · U10B 1 · U11 1 · U12 2) · V13 신규 SVG 없음 |
| 실행 앱 (`apps/`) | **24** | Streamlit **19** (전반부 11: U02 4 · U03 3 · U04 1 · U05 2 · U06 1 / 후반부 8: U08 4 · U09 2 · U10B 1 · U11 1) + 서버 **4** (`unit-08/mcp_care_server.py` FastMCP · `unit-09/care_agent_api.py` FastAPI · `unit-09/care_agent_api_lite.py` FastAPI · `unit-09/a2a_shipping_server.py` A2A) + `daypilot` 풀스택 **1** |
| HTML/JS 실습 페이지 | 2 | `apps/unit-09/static/lab06.html` · `lab07_sse.html` (앱 24개에는 포함하지 않음) |

### 4-3. 문서 간 수치 동기화 결과

| 문서 | 시수 600/336/264/960 | 172 (169+3) | 145 (85+60) | SVG 26 (13+13) | 앱 24 (Streamlit 19 · 서버 4 · DayPilot 1) |
|---|---|---|---|---|---|
| `web/index.html` | ✅ | ✅ | ✅ | ✅ | ✅ (단원 카드 `N강` 13개 일치) |
| `web/pre-mid/reading-guide.html` | ✅ | ✅ | ✅ | ✅ 13 | ✅ 전반부 Streamlit 11 · 전체 24 |
| `web/post-mid/reading-guide.html` | ✅ | ✅ | ✅ (후반부 60) | ✅ 정규 11 + U12 2 | ✅ 24 |
| `web/assets/js/app.js` | — | ✅ (헤더 주석) | — | — | — |
| 단원 `index.html` 13편 | ✅ | — | ✅ (QA에서 4편 수정) | — | ✅ (U08 "Streamlit 앱 4개") |
| `README.md` | ✅ | ✅ (QA에서 수정) | ✅ (QA에서 수정) | ✅ | ✅ (QA에서 수정: 트리 + 실행 명령 24개 반영) |
| `docs/curriculum.md` | ✅ | ✅ (QA에서 수정) | ✅ (QA에서 수정) | ✅ | ✅ (QA에서 수정) |
| `docs/post-mid-textbook-plan.md` §4 | ✅ | ✅ (QA에서 V13 총계표로 재작성) | ✅ | ✅ (정규 24 + U12 2) | ✅ (정규 23 + DayPilot 1) |

---

## 5. 체크리스트 3 — Streamlit 앱 · A2A 서버 · 테스트 스위트

### 5-1. Streamlit `AppTest.from_file(...).run()` — 19/19 PASS

| 앱 | 결과 | 제목 |
|---|---|---|
| `apps/unit-02/01_streamlit_text_and_data.py` | ✅ PASS | 📊 나의 첫 Streamlit LLM 대시보드 |
| `apps/unit-02/02_streamlit_widgets_layout.py` | ✅ PASS | 🎛️ 입력 위젯과 레이아웃 실험실 |
| `apps/unit-02/02b_streamlit_rerun_state.py` | ✅ PASS | 🔄 Rerun 원리와 `st.session_state` 비교 |
| `apps/unit-02/03_first_chatbot.py` | ✅ PASS | 💬 첫 OpenAI 멀티턴 챗봇 |
| `apps/unit-03/00_rag_retriever_playground.py` | ✅ PASS | 🔎 청킹 & 검색기 놀이터 |
| `apps/unit-03/01_rag_chatbot.py` | ✅ PASS | 🥬 프레시마켓 이용가이드 RAG 챗봇 |
| `apps/unit-03/02_langextract_span_highlighter.py` 🆕 | ✅ PASS | 🖍️ 근거 형광펜 검수기 — 추출값이 원문 몇 번째 글자에서 왔나? |
| `apps/unit-04/01_workflow_inspector.py` | ✅ PASS | 🧭 Unit 04 · 일상 워크플로 인스펙터 |
| `apps/unit-05/00_hitl_time_travel_demo.py` | ✅ PASS | ⏸️ LangGraph 정적 HITL · 타임 트래블 데모 |
| `apps/unit-05/01_langgraph_rag_app.py` | ✅ PASS | 🧭 프레시마켓 LangGraph 자기교정 RAG(CRAG) 경로 검증기 |
| `apps/unit-06/01_eval_gate_dashboard.py` | ✅ PASS | 🚦 LLMOps 평가 · 배포 게이트 대시보드 |
| `apps/unit-08/01_agent_tool_memory_chat.py` | ✅ PASS | 📚 동네 도서관 에이전트 |
| `apps/unit-08/02_hitl_approval_chatbot.py` | ✅ PASS | 🙋 동아리 총무 HITL 챗봇 |
| `apps/unit-08/03_jev_decision_playground.py` | ✅ PASS | ⚖️ TypeSafe Jev 의사결정 놀이터 |
| `apps/unit-08/04_handoff_desk_chatbot.py` 🆕 | ✅ PASS | 🔄 프레시마켓 핸드오프 상담 데스크 |
| `apps/unit-09/01_streamlit_sse_care_client.py` | ✅ PASS | 🛎️ 케어 에이전트 — SSE 스트리밍 + HITL 승인 |
| `apps/unit-09/02_a2a_agent_directory.py` 🆕 | ✅ PASS | 📡 사내 A2A 에이전트 디렉터리 & 위임 콘솔 |
| `apps/unit-10b/01_deep_agent_streamlit_studio.py` | ✅ PASS | 🧭 Deep Agent 하네스 스튜디오 |
| `apps/unit-11/01_multiturn_sim_and_gepa_studio.py` 🆕 | ✅ PASS | 🧪 멀티턴 가상 고객 & GEPA 프롬프트 개선 스튜디오 |

신규 앱 상호작용 시나리오(API 비용 $0 경로만): 1-2절 표 참고. 모두 `AppTest` 예외 **0**입니다.

### 5-2. `apps/unit-09/a2a_shipping_server.py` 인프로세스 A2A 왕복 (`httpx.ASGITransport`, 포트·DB·API 키 없음)

```text
GET agent-card: 200
AgentCard: freshmarket-shipping-agent | v 1.0.0 | skills: ['track-shipment'] | streaming: True
send_message streaming=True: events=['task', 'status_update', 'artifact_update', 'status_update'] final=TASK_STATE_COMPLETED artifact=ORD-2026-1001 · 콜드브루 커피세트 · 프레시 새벽배송 · 배송중 · 내일 오전 7시 전
send_message streaming=False: events=['task'] final=TASK_STATE_COMPLETED artifact=ORD-2026-1001 · 콜드브루 커피세트 · 프레시 새벽배송 · 배송중 · 내일 오전 7시 전
unknown order: ['task', 'status_update', 'artifact_update', 'status_update'] -> ORD-9999-0000: 배송 원장에 없는 주문번호입니다.
```

`A2ACardResolver` → `ClientFactory(ClientConfig(...)).create(card)` → `send_message` 순서로 호출했습니다. 스트리밍 이벤트 4개의 순서가 `09-04b` 노트북 `In [4]`의 `assert`와 같고, 없는 주문번호도 예외 없이 `Artifact` 안내문으로 돌아옵니다.

### 5-3. 테스트 스위트 · 배포 게이트

| 명령 | 결과 | 기대 |
|---|---|---|
| `uv run pytest tests/test_care_service_smoke.py tests/test_jev_lab.py -q` | **18 passed** in 6.69s | 18 passed ✅ |
| `uv run python scripts/run_deploy_gate.py` | `"decision": "DEPLOY_ALLOW"`, `exit_code 0`, `checked_cases 2`, `p95_latency_sec 0.1033`, `reasons []`, 프로세스 종료 코드 **0** | DEPLOY_ALLOW ✅ |

### 5-4. 의존성 안정성

| 패키지 | 설치 버전 | 비고 |
|---|---|---|
| `mcp` | **1.30.0** | `pyproject.toml` `mcp>=1.25.0,<2.0.0` |
| `protobuf` | **7.36.2** | `a2a-sdk` 1.3.1 요구와 공존 |
| `torch` | **미설치 (0)** | `uv.lock`에 `torch`·`nvidia-*`·`triton` 항목 **0** |
| V13 신규 | `langextract 1.7.2` · `langgraph-swarm 0.1.0` · `a2a-sdk 1.3.1` · `openevals 0.2.5` · `gepa 0.1.4` | `pyproject.toml` 선언과 일치 |
| 기반 | `langchain 1.5.2` · `langchain-core 1.8.5` · `langgraph 1.2.24` · `streamlit 1.67.0` | V12.x와 같음 |

### 5-5. 작업 공간 정리
- 저장소 루트에 노트북 실행으로 생긴 임시 디렉터리나 스크래치 파일이 **없습니다**(`tmp*`·`scratch*`·`run_dir*`·`test_output*` 검색 0건). QA 스크립트는 모두 세션 스크래치 경로(저장소 밖)에서 실행했습니다.
- `data/eval/unit03_langextract_fixture.json`(12b 앱 첫 화면)과 `data/unit-11/gepa_precomputed_run.json`(05b 저장 → 스튜디오 탭 2 재생)은 앱이 읽는 의도된 fixture입니다. `data/chroma_*`는 `.gitignore`에 등록된 벡터 캐시입니다.

---

## 6. 수정 파일 목록 (QA 게이트)

- **노트북 (4)**: `notebooks/unit-04/01_single_call_vs_prompt_chaining.ipynb`, `notebooks/unit-05/01_state_schema_and_typeddict.ipynb`, `notebooks/unit-05/02_nodes_edges_first_graph.ipynb`, `notebooks/unit-05/04_conditional_edges.ipynb` (`execution_count` 재번호만)
- **웹 (24)**:
  - 가이드 2: `web/pre-mid/reading-guide.html`, `web/post-mid/reading-guide.html`
  - 단원 도입 4: `web/pre-mid/unit-03/index.html`, `web/pre-mid/unit-05/index.html`, `web/post-mid/unit-09/index.html`, `web/post-mid/unit-11/index.html`
  - `Cell N` 재번호 18: `web/pre-mid/unit-05/08~13-*.html` (6), `web/pre-mid/unit-06/01~10-*.html` (10), `web/post-mid/unit-11/04b·05b-*.html` (2, `.output-note` 추가 포함)
- **문서 (4)**: `README.md`, `docs/curriculum.md`, `docs/post-mid-textbook-plan.md`, `docs/reviews/v13-frontier-tier1a-qa-review.md` (본 보고서)

---

## 7. 참고 사항 (결함 아님)

1. **동시 작업 감지**: QA 도중(14:46~14:47 KST) 이 QA 세션이 아닌 다른 세션이 `notebooks/unit-02/04_prompt_5_elements.ipynb`와 `web/pre-mid/unit-02/04-prompt-5-elements.html`을 수정했습니다. 감사기의 "HTML 미수록 셀 줄 합계"가 1369에서 1351로 바뀐 것은 이 수정 때문입니다(정보성 지표이며 숨김 참조는 0 유지). 위 3~5절 결과는 모두 그 이후에 다시 실행한 최종값이고, 해당 페이지도 Raw-Exact 패리티를 통과합니다. 이 두 파일은 본 QA 수정 목록에 넣지 않았습니다.
2. **`N강` 표기 관례**: 단원 배지는 도입 포함(U01·U05 `16강`, U08 `23강`, U11 `11강`)과 레슨만(U03 `21개 실습 강의`, U09 `10강`, U10B `3강`, U12 `12강`) 두 방식이 섞여 있습니다. 어느 쪽이든 실제 페이지 수와 맞고 `app.js`·홈·가이드는 모두 도입 포함 기준으로 통일되어 있어 이번에는 그대로 두었습니다(V12 §8-1과 같은 권고).
3. **`.output-note`가 없는 기존 페이지 21편**: `unit-02/10~12`, `unit-03` 다수, `unit-05/09·13`, `unit-09/09`는 V13 이전부터 콜아웃이나 본문 단락으로 출력을 설명합니다. 이번 범위(V13 신규 강의)에 들지 않아 손대지 않았습니다.
4. **`docs/curriculum.md` 주제 시수**: 주제 행은 강의 묶음 단위의 공식 편성표라 레슨 배지와 1:1로 대응하지 않습니다(V12.1부터 같음). 이번 QA에서는 행 시수를 바꾸지 않고 신규 강의 내용만 덧붙였습니다. 단원별 행 합계는 단원 시수와 같습니다.
5. **U01 과정 A·B**: 배지 합 70h 중 12·13강 14h는 `docs/curriculum.md` "40시간 중 택일" 규정에 따른 선택 심화 트랙입니다. 필수 경로 합계는 정확히 56h입니다.
