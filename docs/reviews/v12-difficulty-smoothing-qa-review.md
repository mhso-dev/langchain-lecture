# V12 전 과정 난이도 평탄화 · 초보자 코드 단순화 · 핸즈온 Streamlit 랩 — 독립 전수 QA 게이트 보고서

- **검수 대상**: V12 구현 패키지 6종 — `W0`, `PKG-A`(U01~03), `PKG-B`(U04~06), `PKG-C`(U07~08), `PKG-D`(U09~11 + 10B), `PKG-E`(U12)
- **검수 범위**: 웹 교재 `162`페이지 전부 · 노트북 `135`개 전부 · `apps/` 실행 앱 `18`개 · 백엔드/CI/DayPilot 테스트 스위트 · README/커리큘럼 문서
- **검수 일자**: 2026-11-29 (로컬 실측)
- **검수 방식**: 저장소 감사기(`scripts/check_notebook_web_sync.py --strict`)에 더해, 감사기와 독립적으로 작성한 교차 검증 스크립트 4종(링크·내비게이션·`data-page`, 마커 기반 Raw-Exact 패리티, 전 코드 블록 Raw-Exact 패리티, `셀 N`/`Cell N`/`In [N]` 라벨 정합성)으로 이중 확인했습니다.

---

## 0. 최종 판정

| 등급 | 게이트 진입 시 발견 | QA 중 수정 | **잔여** |
|---|---:|---:|---:|
| **P0** (실행 불가 · 데이터 손상 · 오답 교재) | 0 | 0 | **0** |
| **P1** (불변식 위반 · 학생 혼란을 직접 유발하는 수치/구조 오류) | 3 | 3 | **0** |
| **P2** (정합성·품질 결함, 학습에는 지장이 적음) | 5 | 5 | **0** |

### ✅ 판정: **PASS** — `P0: 0 / P1: 0 / P2: 0`

`check_notebook_web_sync.py --strict` 종료 코드 **0**, 독립 교차 검증 4종 전부 **0건**, Streamlit 앱 **14/14** `AppTest` 통과, HITL 승인 챗봇 버튼 시나리오 **7/7** 통과, 백엔드·배포 게이트·DayPilot 스위트 전부 기대값과 일치합니다.

---

## 1. Before (V11) → After (V12) 정량 비교

| 지표 | V11 기준선 | V12 패키지 완료 시점(QA 진입) | **V12 최종(QA 후)** |
|---|---:|---:|---:|
| `≥100`줄 코드 셀 | 34 | 0 | **0** |
| `≥60`줄 코드 셀 | 128 | 0 | **0** |
| `>50`줄 코드 셀 | 179 | 0 | **0** |
| `>50`줄 마크다운 셀 | — | 0 | **0** |
| 숨김 정의 참조(HTML이 웹 미수록 셀의 정의를 사용) | 230 | 0 | **0** |
| 웹 미수록 `≥50`줄 셀 | 29 | 0 | **0** |
| 실제 LLM 호출 셀의 하드 `assert` | 253 | **5** (3셀) | **0** |
| HTML 구조 오류 페이지 | — | 0 | **0** |
| `.ipynb` ↔ `.html` 파이썬 코드 블록 Raw-Exact 일치 | — | 892/906 (공백 7건 + 감사기 미탐) | **906/906** |
| `.nb-output-pre` 출력 블록 Raw-Exact 일치 | — | 815/815 | **815/815** |
| 노트북에 저장된 환경 잡음 stderr 출력 | — | 9 | **0** |
| 코드 블록 라벨(`셀 N`·`Cell N`·`In [N]`) 불일치 | — | 14 | **0** |
| 단원별 레슨 시수 배지 합계 ≠ 단원 시수 | — | 2단원 (U05·U06) | **0** |

- 코드 셀 전체 `1,379`개 · 평균 `20.8`줄 · 최장 `50`줄(상한 이내) · `>45`줄 `20`개 · `>40`줄 `63`개.
- V11 기준선 수치(34 / 128 / 179 / 230 / 29 / 253)는 V12 작업 지시서와 이전 감사 기록에서 가져왔습니다. 저장소 git 이력에는 V11 스냅샷이 없어 이 QA에서 다시 측정하지는 못했고, V12 수치는 모두 이번에 직접 측정한 값입니다.
- **새 강의**: `08-03b` 에이전틱 워크플로 5단계(`create_agent`), `08-12b` 병렬화·오케스트레이터 워크플로(Option A), `08-13b` HITL Streamlit 승인 챗봇. **초보자용으로 다시 쓴 강의**: `09-07` fetch + ReadableStream SSE 파서. 세 신규 강의 모두 `app.js` 내비게이션, 후반부 `reading-guide.html`, `unit-08/index.html`에 1회씩 연결되어 있습니다.

---

## 2. QA 중 발견 · 수정 내역 (전부 RESOLVED)

| ID | 등급 | 위치 | 결함 | 조치 | 재검증 |
|---|---|---|---|---|---|
| **P1-01** | P1 | `web/index.html` (3곳), `web/pre-mid/reading-guide.html` (4곳), `README.md` (17곳), `docs/curriculum.md` (2곳), `docs/post-mid-textbook-plan.md` §4 | 오래된 산출물 수치가 남아 있었습니다. `SVG 24종`(실측 **25**), `실행 앱 10개`(실측 **18**), `총 160페이지`(실측 **162**), `노트북 132개 · 후반부 51개`(실측 **135 · 54**), `후반부 정규 57편`(실측 **59**), `Streamlit 앱 7개/8개`(전반부 실측 **10**) | 실측값으로 동기화했습니다. 홈과 README에는 앱 구성(`Streamlit 14 · FastAPI·FastMCP 서버 3 · DayPilot 1`)을 함께 적었고, README의 `apps/` 트리와 실행 명령을 실제 18개 앱 기준으로 다시 썼습니다 | 수치 패턴 재검색 결과 잔존 **0건** |
| **P1-02** | P1 | `web/pre-mid/unit-05/01~07-*.html` 배지 | Part 1 레슨 배지가 분 단위(60~80분, 합계 약 7.8h)여서 단원 합계가 **39.8h ≠ 56h**였습니다 | `docs/curriculum.md` 주제별 시수에 맞춰 시간 단위로 바꿨습니다: State·Node·Edge 8h = 01(4)+02(4) · 조건부·반복·종료 8h = 04(4)+05(4) · 메시지 누적·체크포인트 8h = 03(2)+06(2)+07(4) | U05 = **56h** |
| **P1-03** | P1 | `web/pre-mid/unit-06/08-controlled-experiment.html` | U06 레슨 배지 합계가 **23h ≠ 24h**였습니다 | 커리큘럼에서 가장 비중이 큰 "통제 실험과 비교(8h)"에 해당하는 08강을 `3시간 → 4시간`으로 고쳤습니다 | U06 = **24h** |
| **P2-01** | P2 | `notebooks/unit-08/06` cell 7, `08` cell 18, `10` cell 15 + 짝 HTML | 실제 LLM을 호출하는 셀 안에 결정론적 `assert` 5개가 함께 있었습니다(감사기 ④ 위반). 값 자체는 코드가 보장하는 불변식이었습니다 | 각 셀을 "실제 LLM 호출 셀"과 "결정론적 단언 셀"로 나눴습니다(`06`: 트리밍+불변식 `assert` → LLM 호출, `08`: 에이전트 호출 → 저장소 직접 검색+격리 `assert`, `10`: 셀렉터 에이전트 호출 → 노출 상한 `assert`). `execution_count`, HTML `<!--nb:N-->` 마커, `In [N]` 라벨을 함께 다시 번호 매겼고, `code-hl` 팝오버는 손실 없이 옮겼습니다 | 하드 `assert` **5 → 0**, `nbformat.validate` 통과, 패리티 0건 |
| **P2-02** | P2 | `notebooks/unit-05/05`, `05/13`, `08/04`, `08/13b` | 실행 환경 잡음이 노트북 stderr 출력에 저장되어 있었습니다: LangSmith `429 Monthly unique traces usage limit exceeded` 7건(trace ID 포함), Streamlit `missing ScriptRunContext` 경고 2건 | 잡음 stderr 출력 9건만 지웠습니다(stdout과 HTML은 그대로) | stderr 잡음 **0건** |
| **P2-03** | P2 | `notebooks/unit-09/02·03·05·09` (21셀), 짝 HTML 14블록 | 셀 소스 끝에 줄바꿈이 남아 있었습니다. HTML은 줄바꿈 유무가 블록마다 섞여 있어 Raw-Exact가 7블록에서 깨졌습니다(저장소 감사기는 공백 차이를 잡지 못함) | 노트북과 HTML 양쪽 모두 끝 줄바꿈을 지워 표준 형태로 맞췄습니다 | 코드 블록 **906/906** Raw-Exact |
| **P2-04** | P2 | `web/post-mid/unit-10/08-github-actions-cicd-and-deploy-gate.html` | 이 페이지만 코드·출력 헤더의 `Cell N`이 0부터 셌습니다(코퍼스 표준은 1부터, 14개 라벨) | 1부터 세도록 고쳤습니다 | 라벨 불일치 **0건** (총 1,712개 라벨) |
| **P2-05** | P2 | `README.md` 실행 안내 | 전반부 Streamlit 실행 명령이 7개뿐이었고 `unit-06`, 후반부 Streamlit 4종, `care_agent_api_lite`가 빠져 있었습니다 | `4)`를 전반부 10개로 늘리고 `4-B)` 후반부 4개를 새로 넣었습니다. `lite` 서버와 HTML/JS 랩 열기 방법도 안내했습니다 | README 앱 명령 18개 ↔ `apps/` 실측 일치 |

---

## 3. 체크리스트 1 — 전 코퍼스 동기화 · 셀 길이 · 숨김 참조 · HTML 구조 · Live-Assert

### 3-1. 저장소 감사기 (`uv run python scripts/check_notebook_web_sync.py --strict`)

```text
🔎 노트북 ↔ 웹 동기화 감사 · 범위=ALL · 노트북 135개
  ① 셀 길이   : >50줄 코드 0 · ≥60줄 0(데이터형 0 · 혼합형 0) · ≥100줄 0 · >50줄 마크다운 0
  ② 정합성   : 짝 페이지 133편 · 웹 미수록 ≥50줄 셀 0 · 숨김 정의 참조 0 · 빈 출력 블록 0 · 출력 불일치 0 · 노트북 없음 0
               HTML 미수록 셀 줄 합계 1369 · 그중 HTML 코드가 참조하는 숨김 셀 줄 0
  ③ HTML 구조: 162편 점검 · 오류 페이지 0편
  ④ 하드 assert: 실제 LLM 셀 0개 · assert 0개
STRICT_EXIT=0
```

### 3-2. 독립 교차 검증 (감사기와 별개 로직)

| 항목 | 결과 |
|---|---|
| HTML 페이지 수 | **162** (`index` 1 + `reading-guide` 2 + 단원 `index` 13 + 레슨 146) |
| `web/assets/js/app.js` `COURSE_NAV` 경로 | **162개 · 중복 0** → 존재하지 않는 경로 **0** / 내비게이션에 없는 고아 페이지 **0** |
| `<body data-page>` ↔ 실제 웹 경로 | 불일치 **0** / 162 |
| 내부 `href`·`src` 링크 (코드 블록 제외) | 깨진 링크 **0** / 162페이지 |
| `<footer class="lesson-footer" id="lesson-footer">` ⊂ `<main>` | 감사기 ③ 기준 오류 **0** |
| 마커 기반 블록 패리티 (`<!--nb:N:begin/end-->`, 25페이지 · 279블록) | 코드·출력 불일치 **0** |
| 전 파이썬 코드 블록 Raw-Exact (133 짝 페이지) | **906 / 906** |
| 전 `.nb-output-pre` Raw-Exact (stdout, 끝 줄바꿈 정규화) | **815 / 815** |
| `셀 N`(640) · `Cell N`(482, 1부터) · `In [N]`(590, `execution_count`) 라벨 | 불일치 **0** |
| `.code-hl` 팝오버 1,400개 | `data-tip` 누락·빈 값 **0** |
| 웹 교재 "(전체)" 표기 랩 코드 ↔ 실물 파일 | `09-06` ↔ `lab06.html`, `09-07` ↔ `lab07_sse.html` **EXACT** |

### 3-3. `00_python_bridge.ipynb` 참조 확인
`notebooks/unit-07/00_python_bridge.ipynb`는 실제로 있고(DB 참조 0건), 별도 `.html` 레슨이 아닌 자가 점검 워밍업으로 다음 위치에서 정확한 경로로 안내됩니다.
- `web/post-mid/reading-guide.html` L62(콜아웃 제목), L93(`00b` 행 · "웹 페이지 없음" 명시)
- `web/post-mid/unit-07/index.html` L165(로드맵 표), L221(선행 안내)
- 보조 역참조: `unit-07/06`, `unit-08/10`(② 클로저), `unit-08/12b`(⑥ 최상위 `await`)

모두 `<code>` 경로 표기이며, `.ipynb`를 가리키는 `href`는 없어 깨질 링크도 없습니다.

---

## 4. 체크리스트 2 — 시수 · 개수 불변식

### 4-1. 단원별 레슨 `badge-time` 합계 (단원 `index.html` 제외)

| 구간 | 단원 | 레슨 수 | 배지 합계 | 단원 시수 | 판정 |
|---|---|---:|---:|---:|---|
| Part A | U01 | 15 | **56h** (+ 과정 B 선택 심화 12·13강 14h 별도) | 56h | ✅ |
| | U02 | 13 | **48h** | 48h | ✅ |
| | U03 | 19 | **88h** | 88h | ✅ |
| | U04 | 11 | **64h** | 64h | ✅ |
| | U05 | 13 | **56h** (QA에서 수정: 39.8h → 56h) | 56h | ✅ |
| | U06 | 10 | **24h** (QA에서 수정: 23h → 24h) | 24h | ✅ |
| | **소계** | | **336h** | 336h | ✅ |
| Part B | U07 | 6 | **24h** | 24h | ✅ |
| | U08 | 19 | **104h** | 104h | ✅ |
| | U09 | 9 | **40h** | 40h | ✅ |
| | U10 | 8 | **48h** | 48h | ✅ |
| | U10B | 3 | **8h** | 8h | ✅ |
| | U11 | 8 | **40h** | 40h | ✅ |
| | **소계** | | **264h** | 264h | ✅ |
| 특강 | U12 | 12 | **24h** (12 × 2h) | 24h (특강 32h에 포함) | ✅ |

**정규 600h** (`336h + 264h`) + 중간 프로젝트 `80h` + 최종 프로젝트 `248h` + 특강·현장실습 `32h` = **총 960h** ✅
(U01의 과정 A·B는 `docs/curriculum.md` "40시간 중 택일" 규정에 따른 택일 트랙입니다. 필수 경로(01~11 + 14~15) 합계가 정확히 56h입니다.)

### 4-2. 페이지 · 노트북 · SVG · 앱 개수 (실측)

| 항목 | 실측 | 내역 |
|---|---:|---|
| HTML 페이지 | **162** | 전반부 87 (도입 6 + 레슨 81) · 후반부 정규 59 (도입 6 + 레슨 53) · U12 13 · 홈/가이드 3 |
| 노트북 | **135** | 전반부 81 (U01 15 · U02 13 · U03 19 · U04 11 · U05 13 · U06 10) + 후반부 54 (U07 7 · U08 19 · U09 9 · U10 8 · U10B 3 · U11 8) |
| 한국어 SVG (`web/assets/images/*.svg`) | **25** | 전반부 13 (U01 3 · U02 3 · U03 3 · U04 1 · U05 1 · U06 2) + 후반부 12 (U07 1 · U08 5 (`unit08-middleware-hooks.svg` 포함) · U09 1 · U10 1 · U10B 1 · U11 1 · U12 2) |
| 실행 앱 (`apps/`) | **18** | Streamlit 14 (U02 4 · U03 2 · U04 1 · U05 2 · U06 1 · U08 2 · U09 1 · U10B 1) + 서버 3 (`unit-08/mcp_care_server.py` FastMCP · `unit-09/care_agent_api.py` FastAPI · `unit-09/care_agent_api_lite.py` FastAPI) + `daypilot` 풀스택 1 |
| HTML/JS 실습 페이지 | **2** | `apps/unit-09/static/lab06.html`(48줄) · `lab07_sse.html`(50줄). 서버 없이 더블클릭으로 열리고, FastAPI `/static`으로도 제공됩니다. 앱 18개 수에는 넣지 않았습니다 |

### 4-3. 문서 간 수치 동기화 결과

| 문서 | 시수 600/336/264/960 | 162페이지 | 135 노트북 | SVG 25 (13+12) | 앱 18 |
|---|---|---|---|---|---|
| `web/index.html` | ✅ | ✅ | ✅ (81+54) | ✅ (24 → 25 수정) | ✅ (10 → 18 수정) |
| `web/pre-mid/reading-guide.html` | ✅ | ✅ (160 → 162 수정) | ✅ (후반부 51 → 54 수정) | ✅ 13 | ✅ 전반부 Streamlit 10 (7·8 → 10 수정) |
| `web/post-mid/reading-guide.html` | ✅ | ✅ | ✅ | ✅ 12 (정규 10 + U12 2) | — (앱 개수 미표기) |
| `web/assets/js/app.js` | — | ✅ (주석 · 헤더 162) | — | — | — |
| 단원 `index.html` 13편 | ✅ (단원 배지 = 위 표) | — | ✅ (U08 "노트북 19개 · 104시간" 등) | — | ✅ (U08 "Streamlit 앱 2개") |
| `README.md` | ✅ | ✅ (160 → 162) | ✅ (132/51 → 135/54) | ✅ (24 → 25, 후반부 11 → 12) | ✅ (10 → 18 · 트리/명령 재작성) |
| `docs/curriculum.md` | ✅ | ✅ (160 → 162) | ✅ (132 → 135) | ✅ (24 → 25) | ✅ (10 → 18) |

`app.js` 그룹 라벨의 `(N강)`(도입 포함 페이지 수)은 13개 단원 모두 디스크의 페이지 수와 같습니다(16/14/20/12/14/11/7/20/10/9/4/9/13).

---

## 5. 체크리스트 3 — Streamlit 앱 · 백엔드 · CI 게이트 엔드투엔드 스모크

### 5-1. Streamlit `AppTest.from_file(...).run()` — 14/14 PASS

| 앱 | 결과 | 제목 |
|---|---|---|
| `apps/unit-02/01_streamlit_text_and_data.py` | ✅ PASS | 📊 나의 첫 Streamlit LLM 대시보드 |
| `apps/unit-02/02_streamlit_widgets_layout.py` | ✅ PASS | 🎛️ 입력 위젯과 레이아웃 실험실 |
| `apps/unit-02/02b_streamlit_rerun_state.py` | ✅ PASS | 🔄 Rerun 원리와 `st.session_state` 비교 |
| `apps/unit-02/03_first_chatbot.py` | ✅ PASS | 💬 첫 OpenAI 멀티턴 챗봇 |
| `apps/unit-03/00_rag_retriever_playground.py` | ✅ PASS | 🔎 청킹 & 검색기 놀이터 |
| `apps/unit-03/01_rag_chatbot.py` | ✅ PASS | 🥬 프레시마켓 이용가이드 RAG 챗봇 |
| `apps/unit-04/01_workflow_inspector.py` | ✅ PASS | 🧭 Unit 04 · 일상 워크플로 인스펙터 |
| `apps/unit-05/00_hitl_time_travel_demo.py` | ✅ PASS | ⏸️ LangGraph 정적 HITL · 타임 트래블 데모 |
| `apps/unit-05/01_langgraph_rag_app.py` | ✅ PASS | 🧭 프레시마켓 LangGraph 자기교정 RAG(CRAG) 경로 검증기 |
| `apps/unit-06/01_eval_gate_dashboard.py` | ✅ PASS | 🚦 LLMOps 평가 · 배포 게이트 대시보드 |
| `apps/unit-08/01_agent_tool_memory_chat.py` | ✅ PASS | 📚 동네 도서관 에이전트 |
| `apps/unit-08/02_hitl_approval_chatbot.py` | ✅ PASS | 🙋 동아리 총무 HITL 챗봇 |
| `apps/unit-09/01_streamlit_sse_care_client.py` | ✅ PASS | 🛎️ 케어 에이전트 — SSE 스트리밍 + HITL 승인 |
| `apps/unit-10b/01_deep_agent_streamlit_studio.py` | ✅ PASS | 🧭 Deep Agent 하네스 스튜디오 |

### 5-2. `08-13b` HITL 승인 챗봇 버튼 상호작용 (실제 `gpt-4o-mini` · `AppTest` 클릭 구동) — 7/7 PASS

| # | 시나리오 | 기대 | 결과 |
|---|---|---|---|
| 1 | "남은 예산과 규칙 알려 줘" (조회 · `interrupt_on=False`) | 멈춤 없이 즉시 답변 | ✅ "남은 예산은 200,000원입니다…" |
| 2 | "간식 3만 원어치 주문해 줘" (`when: amount_krw > 50000` 미충족) | 승인 카드 없이 발주 확정 | ✅ `orders=[간식 30,000원]` |
| 3a | "단체 티셔츠 12만 원 발주해 줘" | `place_group_order` 일시 정지 · `approve/reject`만 허용 · Edit UI 없음 | ✅ `allowed=['approve','reject']`, 🔒 안내 표시 |
| 3b | 반려 사유 입력 → ❌ 거절 및 재지시 | 12만 원 발주 미실행 · 에이전트가 사유 반영 | ✅ 발주 원장에 120,000원 없음 · "예산을 45,000원 이하로…" |
| 4a | 새 대화 → "다음 주 MT 공지 써 줘" | `write_club_notice` 정지 · `approve/edit/reject` | ✅ |
| 4b | ✏️ 제목 수정 → "수정한 내용으로 승인" | 수정본만 게시 | ✅ `notices=[{'title': '[수정본] 다음 주 MT 공지', …}]` |
| 5 | 새 대화 → 공지 → ✅ 승인 | 원안 그대로 게시 | ✅ `notices=['다음 주 MT 공지']` |

`AppTest` 예외 **0건**. `08-13b` 노트북 `In [8]`이 출력하는 앱 핵심 배선 줄 번호(28·60·80·90·94·95·103·126·128·134·136·140·146, 총 146줄)도 현재 앱 파일과 같습니다.

### 5-3. 백엔드 · MCP · 배포 게이트 · DayPilot

| 명령 | 결과 | 기대 |
|---|---|---|
| `uv run pytest tests/test_care_service_smoke.py -q` | **6 passed** in 6.26s | 6 passed ✅ |
| `uv run python scripts/run_deploy_gate.py` | `"decision": "DEPLOY_ALLOW"`, `exit_code 0`, `checked_cases 2`, `p95_latency_sec 0.1188`, `reasons []` | DEPLOY_ALLOW ✅ |
| `cd apps/daypilot && PYTHONPATH=backend/src uv run pytest backend/tests legacy/test_characterize_legacy.py -q` | **32 passed** in 2.13s (backend 27 + legacy 특성화 5) | 32 passed ✅ |
| `cd apps/daypilot/frontend && npx tsc --noEmit` | 출력 없음 · **exit 0** | exit 0 ✅ |
| `cd apps/daypilot && uv run python scripts/check_api_types.py` | `[OK] API contract check passed: 3 enums & 14 models 100% synchronized.` | OK ✅ |
| `node --check` (`lab06.html` · `lab07_sse.html` · `static/index.html`의 인라인 `<script>` 추출본) | 3/3 **OK** | 문법 오류 0 ✅ |
| 랩 HTML 태그 균형 (`HTMLParser`) | 닫히지 않은 태그 0 (`<meta … />` 자기 닫힘 표기만 감지) | ✅ |

※ DayPilot `pytest`는 `AGENTS.md`/`README.md`에 적힌 대로 `PYTHONPATH=backend/src`를 지정해야 합니다(지정하지 않으면 수집 단계에서 import 오류).

---

## 6. 체크리스트 4 — V10 · V11 회귀 & 사용자 예시 강의 점검

### 6-1. 레거시 회귀
- `'보이스노트'` · `'SRE 배타 락 장애 로그'`: `web/` · `notebooks/` · `apps/` · `src/` · `data/` 전수 검색 **0건** ✅

### 6-2. V10 3-Tier HITL 정본 아키텍처 유지
| 계층 | 위치 | 확인 |
|---|---|---|
| Tier 1 · 정적 중단 | `notebooks/unit-05/07` | `interrupt_before` **13**회 · `InMemorySaver` ✅ |
| Tier 2 · DB 없는 미들웨어 | `notebooks/unit-08/13`, `13b`, `apps/unit-08/02_hitl_approval_chatbot.py` | `HumanInTheLoopMiddleware` 12 / 2 / 2회, `InMemorySaver`, DB 참조 **0** ✅ |
| Tier 3 · 영속 | `notebooks/unit-09/03·04·05` (`AsyncPostgresSaver` 7·4·2회), `notebooks/unit-10b/03` (`create_deep_agent` 9회) | ✅ |
| DB-free 경계 | `unit-08` 19개 중 DB 사용은 학습 목표상 원장 조회가 핵심인 `08-02` **1개뿐**(V10 감사와 같음). 신규 `08-03b`·`08-12b`·`08-13b`와 `unit-10b` 3개, `unit-07/00_python_bridge`는 `psycopg`·`post_mid_db` **0** | ✅ |

### 6-3. 초보자 관점 예시 강의 점검

| 강의 | 코드 블록 / 최장 | 구성 | 소견 |
|---|---|---|---|
| `08-13` 읽기·쓰기 분리와 HITL | 18블록 / 35줄 (평균 20.1) | 10개 절: 왜 필요한가 → 준비 → 조회 통과·쓰기 정지 → 4대 결정(approve·edit·reject·respond) 각 1절 → 병렬 1:1 → `when` 조건부 → [심화 15%] `interrupt()` | 결정 하나에 절 하나씩이라 한 번에 개념 하나만 다룹니다. 콜아웃 12개 · 출력 읽기 4개 · 팝오버 11개 |
| `08-13b` HITL Streamlit 승인 챗봇 | 11블록 / 33줄 (평균 15.0) | rerun 원리 → 도구 3종·정책 → "버튼 1개 = 함수 1번" → 버튼 시뮬레이션 → 완성 앱 읽기 → 실행 미션 3가지 | 노트북에서 버튼 로직을 먼저 함수로 확인하고 앱으로 옮기는 2단계 구성이 초보자에게 적합합니다. 앱이 146줄로 짧고, 5-2절 클릭 시나리오가 실제로 동작합니다 |
| `09-07` fetch SSE 파서 (초보자용 재작성) | 8블록 / 50줄 (`lab07_sse.html` 전체) · 파이썬 셀 최장 30줄 | JS 문법 10개를 파이썬 문장과 짝지은 카드 → 핵심 18줄 루프 → `split("\n\n")`+`pop()` 버퍼 추적(파이썬 `print`) → FastAPI 2경로 → 두 겹 오류 배너 → Streamlit ↔ JS 비교 | "조각이 오면 버퍼에 붙이고, `\n\n`으로 잘라서, 완성된 프레임만 그린다"는 한 문장으로 학습 목표를 요약합니다. `lab07_sse.html`은 서버 없이 열리고 웹 표기와 실물이 정확히 같습니다. "18줄" 블록은 콘솔 원본 18줄에서 `else if → if` 한 줄만 단순화했고, 원본은 `In [1]`이 그대로 출력해 줍니다(문제 아님) |

### 6-4. 작업 공간 정리
- 저장소 루트에 `tmp_hitl_lab` 같은 임시 디렉터리나 스크래치 파일 **없음**. QA 스크립트는 모두 세션 스크래치 경로(저장소 밖)에서 실행했습니다.
- `data/chroma_*`는 `.gitignore`(`data/chroma_*/`)에 등록된 의도된 벡터 캐시이고, `data/faiss_u03_10`·`data/unit-08`·`data/unit-11`은 노트북이 참조하는 실습 데이터입니다.

---

## 7. 수정 파일 목록 (QA 게이트)

- **노트북 (11)**: `notebooks/unit-05/05_loops_and_termination.ipynb`, `notebooks/unit-05/13_streamlit_graph_path_app.ipynb`, `notebooks/unit-08/04_skill_progressive_disclosure_basics.ipynb`, `notebooks/unit-08/06_short_term_compaction_trim_and_summary.ipynb`, `notebooks/unit-08/08_runtime_context_and_3step_isolation_test.ipynb`, `notebooks/unit-08/10_mcp_client_and_tool_exposure_control.ipynb`, `notebooks/unit-08/13b_hitl_streamlit_approval_chatbot.ipynb`, `notebooks/unit-09/02·03·05·09_*.ipynb` (4)
- **웹 (18)**: `web/index.html`, `web/pre-mid/reading-guide.html`, `web/pre-mid/unit-05/01~07-*.html` (7), `web/pre-mid/unit-06/08-controlled-experiment.html`, `web/post-mid/unit-08/06·08·10-*.html` (3), `web/post-mid/unit-09/02·03·05·09-*.html` (4), `web/post-mid/unit-10/08-github-actions-cicd-and-deploy-gate.html`
- **문서 (4)**: `README.md`, `docs/curriculum.md`, `docs/post-mid-textbook-plan.md` (§4 총계표 V12 실측화), `docs/reviews/v12-difficulty-smoothing-qa-review.md` (본 보고서)

---

## 8. 참고 사항 (결함 아님)

1. **`N강` 표기 관례**: 단원 배지의 `N강`은 단원마다 도입 페이지를 포함해 셀 때도(U08 20강 · U10 9강 · U11 9강) 레슨만 셀 때도(U09 "9강 세분화" · U10B 3강 · U12 12강) 있습니다. 어느 쪽이든 실제 페이지 수와는 맞으므로 이번에는 고치지 않았습니다. 다음 버전에서 하나로 통일하기를 권합니다.
2. **로컬 PostgreSQL 실습 스키마**: 노트북과 테스트가 만든 `care_*`·`daypilot_test` 스키마 72개가 로컬 DB에 남아 있습니다. 모두 실행할 때마다 `DROP … CASCADE` 후 다시 만드는 방식이라 결과에 영향이 없고, 다른 작업자가 동시에 쓸 수 있어 지우지 않았습니다.
3. **U12 코드 블록**: `핵심 원리 발췌 — 전체 실행 정본은 apps/daypilot/… 참조`로 표기된 10개 블록은 의도된 발췌본이라 전체 파일과의 Raw-Exact 대상이 아닙니다. 해당 실물 파일은 5-3절 테스트로 검증했습니다.
4. **`docs/post-mid-textbook-plan.md` §1~3**: 집필 계획 당시의 단원별 표를 기록으로 남겨 두었고, §4 상단에 "V12 실측 총계는 아래 표 기준"이라는 안내를 추가했습니다.

---

## 9. V12.1 부록 — `RunnableConfig` 연결 스레드 (`03-04b` 신규 + `05-05` · `05-07` · `06-02` · `08-08` 브리지)

- **검수 일자**: 2026-11-30 (로컬 실측) · 설치 버전 `langchain 1.5.2` · `langchain-core 1.8.5` · `langgraph 1.2.24` · `langchain-openai 1.8.5`
- **API 확인**: `RunnableConfig` · `ConfigurableField`(`langchain_core.runnables`), `.configurable_fields()` · `.configurable_alternatives()` · `.with_config()`, `create_agent(..., context_schema=...)`(`langchain.agents`), `ToolRuntime`(`langchain.tools`) 모두 경고 없이 동작. `ensure_config()`가 모르는 최상위 키를 `configurable`로 옮기는 것과 `configurable` 안의 `recursion_limit`은 적용되지 않는 것(`GraphRecursionError` 한도 10007 vs 3)을 실측해 `05-05` · `05-07` 브리지 문구에 반영했습니다.

### 9-1. 변경 내역

| 구분 | 내용 |
|---|---|
| 신규 강의 `03-04b` (`2시간 · 04b강`) | `web/pre-mid/unit-03/04b-runnable-config-and-runtime-configure.html` + `notebooks/unit-03/04b_runnable_config_and_runtime_configure.ipynb` — 6대 필드 지도 표 → `RunnableLambda(config)` 자동 전파 → `with_config` 프리셋 → `configurable_fields`(`llm_temperature`) → strict/creative 프리셋 2줄 → `configurable_alternatives`(`general`/`kids`/`vip`) → Streamlit 위젯 배선(`PreviewST` 대역, 서버 불필요) → 실습 + `config_specs` 오타 점검. 코드 셀 7개(16~30줄), 마크다운 최장 20줄, `.code-hl` 팝오버 6개, `.output-note` 6개, `callout-pitfall`(키 오타 → 조용히 기본값) |
| 시수 재배분 (U03 = 88h 유지) | `03-04b` +2h, `03-09` 6h → 5h, `03-14` 6h → 5h. `unit-03/index.html` 로드맵에 04b 행 추가 · Part 1 10h → 12h · Part 3 24h → 23h · Part 4 36h → 35h. `docs/curriculum.md` U03 주제 시수 8/16/20 → 10/15/19 (합계 88h) |
| `03-04` 전방 안내 | 끝부분에 `🔗 다음 강의 — 04b` 콜아웃 추가 |
| 브리지 콜아웃 | `05-05`(`recursion_limit`은 최상위 필드 · 노드 `(state, config: RunnableConfig)`), `05-07`(`thread_id` · `checkpoint_id`는 `configurable` 칸), `06-02`(`tags` · `metadata` · `run_name` · `with_config`는 관측 필드) |
| `08-08` 6절 신규 | 방식 A(`config["configurable"]["user_id"]`) vs 방식 B(`@dataclass UserContext` + `context_schema` + `ToolRuntime`) 1:1 비교표 + `RuleChatModel`($0 · DB 없음) 코드 셀 2개(32줄 · 19줄). 정상 호출은 둘 다 `PREMIUM`, 키 오타 `usr_id`는 A가 조용히 `미지정`으로 끝까지 실행 · B는 `TypeError`로 호출 전 차단. 노트북 전체 재실행(실제 `gpt-4o-mini` + 임베딩) 후 기존 HTML 출력 블록 9개를 새 실행 결과로 갱신하고 새 블록 2개(`In [15]` · `In [16]`)를 추가, 기존 실습 블록 `<!--nb:15-->`/`In [15]` → `17` 재번호 |
| 내비게이션 · 수치 | `app.js` 04b 항목 추가 · U03 `(20강)` → `(21강)` · `162페이지(159편)` → `163페이지(160편)`. `web/index.html` · 전·후반부 `reading-guide.html` · `README.md` · `docs/curriculum.md` · `docs/post-mid-textbook-plan.md` §4: 총 **163페이지 / 단원 160편**, 노트북 **136개(전반부 82)**, 전반부 단원 페이지 **88편(세분화 82)**, U03 노트북 **20개** |

### 9-2. 검증 결과

```text
🔎 노트북 ↔ 웹 동기화 감사 · 범위=ALL · 노트북 136개
  ① 셀 길이   : >50줄 코드 0 · ≥60줄 0(데이터형 0 · 혼합형 0) · ≥100줄 0 · >50줄 마크다운 0
  ② 정합성   : 짝 페이지 134편 · 웹 미수록 ≥50줄 셀 0 · 숨김 정의 참조 0 · 빈 출력 블록 0 · 출력 불일치 0 · 노트북 없음 0
               HTML 미수록 셀 줄 합계 1369 · 그중 HTML 코드가 참조하는 숨김 셀 줄 0
  ③ HTML 구조: 163편 점검 · 오류 페이지 0편
  ④ 하드 assert: 실제 LLM 셀 0개 · assert 0개
STRICT_EXIT=0
```

| 독립 교차 검증 (감사기와 별개 로직) | 결과 |
|---|---|
| HTML 페이지 · `COURSE_NAV` 경로 | **163 / 163** · 중복 0 · 깨진 경로 0 · 고아 0 · `data-page` 불일치 0 · 깨진 내부 링크 0 |
| `03-04b` 노트북 실행 | 코드 셀 7/7 · 오류 0 · stderr 0 |
| `08-08` 노트북 재실행 | 코드 셀 17/17 · 오류 0 · stderr 0 · `soft_check` 3/3 통과 |
| `03-04b` · `08-08` 코드 블록 Raw-Exact | **7/7** · **17/17** (`셀 N` · `In [N]` 라벨 일치) |
| `03-04b` · `08-08` `.nb-output-pre` Raw-Exact | **7/7** · **10/10** |
| 전 코퍼스 `Python ·` 머리말 코드 블록 Raw-Exact | **1,275 / 1,275** |
| 단원 시수 배지 합계 | U03 **88h**(20강) · Part A **336h** · Part B **264h** · 정규 **600h** · 전체 **960h** 불변 |

> 참고(이번 변경 범위 밖, 기존 상태): 독립 검사기는 손대지 않은 `unit-04/01` · `unit-05/01·02·04`의 `In [N]` 라벨 20개(노트북 `execution_count`가 비어 있거나 순서가 섞여 HTML이 순번으로 표기)와 `unit-06/07~10`의 LangSmith 실험 링크 발췌 출력 8개를 따로 표시합니다. 이번 V12.1에서 수정한 페이지에는 해당 사항이 없습니다.

---

## 10. V12.2 부록 — TypeSafe `Jev` 의사결정 모델 2부작 (`08-15b` 기초 · `08-15c` 실전) 복원·확장

검수일: 2026-11-30 KST. V8에서 제거됐던 TypeSafe `Jev` 교재를 V12 초보자 표준(코드 셀 15~38줄 · 50줄 상한)으로 **2개 강의**로 다시 만들었습니다. 판정: **PASS** (`P0 0 / P1 0 / P2 0`).

### 10-1. 변경 내역

| 구분 | 내용 |
|---|---|
| 공용 도우미 | `src/langchain_lecture/jev_lab.py` 신규 — `make_jev_classifier()`가 `TYPESAFE_API_KEY` 유무에 따라 실제 `TypeSafeClassifier`(`LIVE_API`) 또는 같은 클래스에 `httpx2.MockTransport`를 `client=`/`async_client=`로 주입한 분류기(`EDU_MOCK`)를 반환. `confidence`는 TypeSafe 공식 문서 공식(`Choice` = `(p_max − 1/n)/(1 − 1/n)`, `Score` = MAD 기반)과 동일. `__init__.py` 지연 재노출 추가 |
| 신규 강의 | `08-15b` [의사결정 모델 ① 기초] `3시간` (노트북 11코드셀, 최대 22줄) · `08-15c` [의사결정 모델 ② 실전] `3시간` (9코드셀, 최대 38줄) |
| 신규 SVG · 앱 · 테스트 | `web/assets/images/unit08-typesafe-jev-architecture.svg` · `apps/unit-08/03_jev_decision_playground.py`(111줄) · `tests/test_jev_lab.py`(12건) |
| 미들웨어 임포트 | `langchain_typesafe.experimental.middleware.*`는 0.1.0부터 deprecated(경고 출력)이므로 공식 경로 `langchain.agents.middleware.ModelRouterMiddleware / AutoModeMiddleware`에 `classifier=`를 넘기는 방식으로 수록하고 교재에 명시 |
| 시수 재배분 (U08 = 104h 불변) | `09` 8→6 · `10` 7→6 · `15` 6→5 · `16` 8→6 (−6h) / `15b` +3 · `15c` +3. 레슨 일차 배지도 누적 시수 기준으로 재계산(`10`~`15`) |
| 브리지 | `05-04`(조건부 간선 → Jev 미리 보기) · `08-03b`(수동 `@wrap_model_call` → `ModelRouterMiddleware`) · `08-13` · `08-15`(HITL · GEV · Jev 다층 방어) |
| 수치 동기화 | `app.js`(U08 `(22강)`, 15b·15c 항목), `web/index.html`, 전·후반부 `reading-guide.html`, `unit-08/index.html`, `README.md`, `docs/curriculum.md`, `docs/post-mid-textbook-plan.md` |

### 10-2. 검증 결과

```text
🔎 노트북 ↔ 웹 동기화 감사 · 범위=ALL · 노트북 138개
  ① 셀 길이   : >50줄 코드 0 · ≥60줄 0(데이터형 0 · 혼합형 0) · ≥100줄 0 · >50줄 마크다운 0
  ② 정합성   : 짝 페이지 136편 · 웹 미수록 ≥50줄 셀 0 · 숨김 정의 참조 0 · 빈 출력 블록 0 · 출력 불일치 0 · 노트북 없음 0
  ③ HTML 구조: 165편 점검 · 오류 페이지 0편
  ④ 하드 assert: 실제 LLM 셀 0개 · assert 0개
--strict 종료 코드 0
```

| 검사 | 결과 |
|---|---|
| `nb:N` 마커 블록 raw-exact (독립 검사기, 전 코퍼스) | 코드 **301/301** · `.nb-output-pre` **255/255** 일치 |
| HTML 페이지 · `COURSE_NAV` | **165 / 165** · 깨진 경로 0 · 고아 0 · `data-page` 불일치 0 · 깨진 로컬 링크 0 · `node --check` 통과 |
| 시수 | U08 레슨 배지 21편 = **104h** · Part B **264h** · Part A **336h**(변경 없음) → 정규 **600h** · 총 **960h** |
| 수량 | HTML **165**(단원 162 + 홈/가이드 3, 후반부 정규 61) · 노트북 **138**(후반부 56, U08 21) · SVG **26**(후반부 13 = 정규 11 + U12 2) · 실행 앱 **19**(Streamlit 15) |
| 노트북 실행 | 15b·15c 모두 `LIVE_API`(`jev-1.14.0`)로 전 셀 실행·저장, error/stderr/execute_result **0**. `TYPESAFE_API_KEY=` 강제 `EDU_MOCK` 재실행도 오류 0 |
| `Choice` 확률 합계 | 선택지 2·3·4·5·7개 × 문의 5종에서 `abs(sum−1) < 1e-6`, 서버 `confidence` = 공식 재계산 값 |
| 거버넌스 | ① 조회 실행 ② `APPR-2026-901` 환불 1건 반영 ③ `SYSTEM OVERRIDE` 무티켓 500,000원 → `AutoMode` 위험 확률 0.98 차단 · 원장 변경 0 · 형식만 맞는 가짜 티켓은 2차 원장 검사에서 `DENIED` (LIVE·EDU_MOCK 동일) |
| Streamlit `AppTest` | 프리셋 3종(✅ 자동 처리 · ✅ 자동 처리 · 🛑 사전 차단) + 직접 입력(⏸️ 이관) + 슬라이더 0.90, LIVE·EDU_MOCK 모두 예외 0 |
| `uv run pytest tests/test_jev_lab.py` | **12 passed** |

> 참고: `langgraph-jev`(PyPI 0.1.0, 커뮤니티 패키지)의 `JevNode`는 15c에서 패턴 소개만 하며 설치·의존성 추가는 하지 않았습니다(`pyproject.toml`·`uv.lock` 무변경). EDU_MOCK의 확률·usage는 교육용 값으로, 실서버 보정 성능 증거가 아님을 교재와 도우미 docstring에 명시했습니다.
