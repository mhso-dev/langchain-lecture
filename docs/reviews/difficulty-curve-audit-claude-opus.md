# 전 과정 난이도 곡선 감사 · 완화 설계도 (Claude Opus 종합판)

> **대상**: 2027 한국경제신문 × 토스뱅크 LLM 개발자·엔지니어 과정 전체. `web/index.html`, `web/pre-mid/*`, `web/post-mid/*`(HTML 157쪽 = 강의 144 + 단원 도입 13), `notebooks/unit-01 ~ unit-11`(**132개 노트북 전수**), 보조 자산 `apps/*`, `src/langchain_lecture/*`, `deploy/unit-10/*`, `tests/test_care_service_smoke.py`, `scripts/run_deploy_gate.py`, `apps/daypilot/*`
> **근거**: Claude Opus 샤드 감사 4건(Unit 01~03 / 04~06 / 07~08 / 09~12+10B)의 전수 정독 결과를 하나로 합치고, 단원 경계 7곳을 원본 파일로 직접 다시 확인했으며(§1-5), 132개 노트북의 코드 셀 줄 수를 **한 가지 기준으로 다시 계측**했습니다(§4-B).
> **원칙**: 읽기 전용 감사입니다. `web/`·`notebooks/`·`src/`·`data/`·`apps/`·`tests/`·`scripts/`의 파일은 하나도 고치지 않았습니다. 처방에 나오는 "신설·이동·분할"은 **다음 완화 작업에 넘기는 명세**입니다.
> **시수 제약**: 모든 처방은 정규 수업 `600h`(전반부 336h + 후반부 264h)와 전체 `960h`를 바꾸지 않습니다. 시간이 더 필요한 처방에는 같은 단원 안에서 시간을 덜어 오는 **합계 0 재배분표**를 붙였습니다.
> **작성일**: 2026-11-29 · 줄 번호는 모두 이 날짜의 작업 트리 기준입니다.

---

## 0. 읽는 법 — 표기 규약 통일

### 0-1. 셀·줄 표기 (샤드마다 달랐던 표기를 이 문서에서 통일)

| 이 문서 표기 | 의미 | 샤드 원문에서 같은 셀을 가리키던 표기 |
|---|---|---|
| `nb cN` | 노트북 JSON의 **0부터 세는 셀 인덱스**(마크다운 셀 포함) | 샤드 2 `idxN`, 샤드 3 `nb cN`, 샤드 4 `nb[N]` |
| `(셀 N+1)` | 웹 교재가 쓰는 **1부터 세는 셀 번호**(마크다운 셀 포함) | 샤드 1 `셀N` — 예: 샤드 1 `03-13c · 셀12` = 이 문서 `03-13c nb c11 (셀12)` |
| `L123` | 노트북은 셀 안 줄 번호(샤드 2) 또는 `.ipynb` 파일 줄 범위(샤드 1), HTML은 원본 `.html` 줄 번호 | 각 샤드 원문의 표기를 §3 원문 보존 블록에서 그대로 유지 |
| `In [N]` / `Cell N` | HTML 코드 블록 헤더 라벨(Unit 08 = 코드 셀 순번, Unit 07 = 전체 셀 1부터) | 샤드 3 §7-4 참고 |

> ⚠️ §3 각 단원의 "절벽 해부(원문 보존)" 블록과 부록 A~D는 샤드 원문을 **고치지 않고** 옮겼습니다. 그 안의 `§`·`C`·`처방 N` 번호는 **해당 샤드 내부 번호**입니다(예: 샤드 2의 `§6-4(A)` = 부록 B의 해당 절).

### 0-2. 점수·점프 기준

| 항목 | 정의 |
|---|---|
| **체감 난이도** | 1.0~10.0. 각 샤드가 신규 개념 수, 최대 셀 크기, 선수지식 공백, 추상화 계층 수, 배정 시수 대비 분량, 블랙박스 비중을 종합해 매긴 값을 **그대로** 씁니다. |
| **샤드 Δ** | 샤드가 기록한 원래 점프 폭. 일부는 직전 **단원 도입(인덱스) 페이지** 대비였습니다(예: 06-01 "+3.0", 11-01 "+4.0"). |
| **정규화 Δ (이 문서 기준)** | **직전 강의 대비**(인덱스 페이지는 건너뜀). 단원 경계는 앞 단원의 마지막 강의와 비교합니다(04-01↔03-16, 07-01↔06-10, 12-01↔06-10, 12-05↔11-08, 09-01↔08-16, 10B-01↔10-08, 11-01↔10B-03). |
| **S (Severe Cliff)** | 정규화 Δ ≥ **+2.0** |
| **M (Moderate Spike)** | **+1.5** ≤ 정규화 Δ < +2.0 |
| **Q (정성 절벽)** | 수치 Δ는 작지만 선수지식 역전, 질적 전환, 과부하 고원, 시점 블라인드(43·86일차)가 있는 강의입니다. 개수 집계에는 따로 표시합니다. |
| **Wall-of-Code** | 노트북 코드 셀 **≥ 60줄**(`source`를 줄 단위로 센 값, 빈 줄·주석 포함). 132개 노트북을 같은 스크립트로 다시 쟀습니다(§4-B). 샤드들이 쓴 기준은 ≥ 55줄이었습니다. |

### 0-3. 샤드 간 점수 보정 메모 (중요)

네 샤드는 서로 다른 기준점에서 점수를 매겼습니다. 샤드 1은 과정 A 입문자 절대 척도, 샤드 2는 `03-16 = 5.0`, 샤드 3은 "Part A 말미 ≈ 5.0", 샤드 4는 "5.0 = Unit 08 평균"을 기준으로 삼았습니다. 그래서 경계에서 쓴 **추정치가 서로 맞지 않았습니다**. 샤드 3은 Unit 06 끝을 ≈5.0으로 잡았지만 샤드 2는 06-10을 7.5로 매겼고, 샤드 4가 추정한 `08-16 ≈ 6.0`과 `06-10 ≈ 5.0`도 실제 샤드 값(8.0과 7.5)과 다릅니다.
이 문서는 경계 Δ를 **양쪽 샤드의 실제 점수로 다시 계산**했고(§1-5), 그래서 일부 판정이 샤드 원문과 다릅니다. 예를 들어 06-01과 11-01은 인덱스 대비로는 S였지만 정규화하면 각각 M과 0(고원 유지)입니다. 서로 다른 단원의 **절대 점수 비교에는 ±1.0 정도의 불확실성**이 있습니다. 같은 단원 안의 Δ와 순위는 믿을 수 있습니다.

---

## 1. Executive Summary — 전 과정 난이도 곡선 진단

### 1-1. 한 문단 결론

이 과정의 곡선은 **"완만한 출발 → 톱니형 상승 → 봉우리 6개 → 시점 블라인드 2곳"**으로 요약됩니다. Unit 01 과정 A(01~08강)는 Δ ≤ +0.5로 이 과정에서 가장 잘 설계된 구간입니다. 그러나 **01-11(신규 개념 20개)**부터 개념이 몰리기 시작하고, "과정 A는 12~13강을 건너뛰어도 된다"는 약속은 02-07에서 깨집니다(`@classmethod`와 데코레이터 적층이 설명 없이 등장). 전반부는 **03-13b~03-15의 8.0~8.5 고원**(가장 무거운 13c·14b에 각 2h), **05-10~05-12의 복붙 벽**(158·242·270줄 셀), **06-03/06-05의 평가기 순서 역전과 정규식 절벽**에서 정점을 찍습니다. **43일차 Unit 12 Part 1**(평균 4.5)은 숫자로는 가장 쉬운 구간이지만, 예시와 템플릿이 아직 배우지 않은 FastAPI·SQL·HTTP 409·pytest 어휘로 쓰여 있어 **"쉬워 보이는데 읽을 수 없는" 선수지식 역전 구간**입니다. 후반부는 **07-06(`yield`를 처음 보는데 바로 비동기 풀)**, **08-03b(9.5 · 과정 최고점 · 4h에 458줄)**, **10-04(Δ +4.0 · 과정 최대 점프)**, **11-04(199줄 셀)**에서 치솟습니다. 그사이 "쉬운 강의 직후 급상승" 패턴이 4번 되풀이됩니다(09-06→07, 10-03→04, 11-07→08, 08-04 급락). 마지막 **86일차 Unit 12 Part 2**는 43일 공백 뒤 복습 장치 없이 다시 시작하고, 끝 강의 12-12는 **JS를 한 줄도 직접 써 보지 않은 학습자**에게 React 19 + TypeScript + Tailwind를 바로 읽게 합니다.

근본 원인은 6가지로 모입니다. **① 선수지식 역전**(async·`yield`·도구 호출·미들웨어·pytest·JS를 설명보다 먼저 사용), **② 복붙 재선언 벽**(`resolve_target_version` 6곳, 가짜 채팅 모델 4종, 지표 함수 3회), **③ 숨김·블랙박스 코드**(HTML에서 안 보이는 노트북 셀 602줄, 웹 미수록 대형 셀 13개, `eval_utils`의 게이트·폴백 몽키패치), **④ 시수와 밀도의 역배분**(08-03b 114.5줄/h vs 08-04 26.5줄/h, 03-13c 153줄/h vs 03-12 21줄/h), **⑤ 비결정적 LLM 출력에 거는 하드 `assert`와 밝히지 않은 연출 데모**, **⑥ 시뮬레이션 세금**(Unit 10이 Dockerfile·compose·workflow 원문 대신 Python 파서를 가르침).
**좋은 소식도 있습니다.** 대부분의 처방은 셀 분할, 워밍업 미니 셀, 공용 모듈 import, 콜아웃 추가처럼 **시수를 바꾸지 않는 편집**입니다. 시간이 필요한 곳(08-03b, 03-13c/14b, 10B-03, 07-06, 08-14/15)은 같은 단원 안의 저밀도 강의(08-04/05, 03-12, 10B-01, 07-02/04)에서 덜어 와 **합계 0으로 맞출 수 있습니다**.

### 1-2. 거시 곡선 (Day 1 → Day 43 → Day 53 → Day 85 → Day 86)

```
체감 난이도 (● 단원 평균, ▲ 단원 최고점)
 9.5 ┤                                                ▲08-03b
 9.0 ┤                                                          ▲10-04       ▲11-04
 8.5 ┤            ▲03-15   ▲05-11 ▲06-05          ▲07-06    ▲09-04     ▲10B-02/03        ▲12-12
 8.0 ┤                                                                ●10B
 7.5 ┤  ▲01-13             ▲04-06
 7.0 ┤      ▲02-09                    ●06                ●08                    ●11
 6.5 ┤            ●03                           ●07           ●09                         ●12b
 6.0 ┤                          ●05                                ●10
 5.5 ┤                    ●04
 5.0 ┤      ●02                              ▲12a(5.0)
 4.5 ┤  ●01                                  ●12a
     └──U01───U02───U03───U04───U05───U06──┬─U12a─┬──U07───U08───U09───U10──U10B──U11──┬─U12b──
       Day 1 ──────── 24 │25─29│30 ──── 42 │  43  │53─55│56─68│69─73│74─79│ 80 │81─85 │86─87
                         ←──── 전반부 336h ────→ 중간PJ  ←──────────── 후반부 264h ──────→ 최종PJ
```

| 구간 | 일차 | 형태 | 진단 |
|---|---|---|---|
| U01 01~08 (과정 A) | 1~ | 완만한 직선(Δ ≤ +0.5, 평균 2.9) | **모범 구간입니다. 그대로 두세요.** |
| U01 09~13 | ~5일차 | 가파른 계단 + 과정 B 고원(7.0~7.5) | 01-11 신규 개념 20개, 과정 A 생략 약속 위반이 Unit 02~03으로 이어짐 |
| U02 | ~14 | 리셋 후 계단(06·08·09 범위 폭주), Streamlit 패러다임 혼선 | 02-06 M(+1.5) |
| U03 | 14~24 | 하루(14일차)에 +2.0, 톱니(07·10), **13b~15 고원 8.0~8.5** | 03-07 S, 03-15 async 역전, 13c·14b 2h 과밀 |
| U04 | 25~29 | **오후 절벽 톱니**(짝수 강의마다 상승) | 04-08 S, 04-06 비동기 첫날 오후 |
| U05 | 30~ | 완만 → 07 급등 → **09~12 4연속 상승**(누적 +4.0) → 급락 | 05-07 S(+3.0), 05-09 S, 05-11/12 복붙 벽 |
| U06 | ~42 | **6.5 이상이 7강 연속인 고원** + 봉우리 2개(06-03, 06-05) | 06-05 S(+3.0), 06-07 S |
| **U12 Part 1** | **43** | 수치로는 휴지기(평균 4.5) | **선수지식 역전**: 예시와 템플릿이 아직 배우지 않은 어휘로 쓰여 있음(§4-C) |
| U07 | 53~55 | 톱니 → 끝에서 질적 절벽 | 07-03·05·06 M 3연속, 07-06 `yield`·async |
| U08 | 56~68 | **03b 첨탑(9.5)** → −4.0 급락 → 거버넌스 고원(7.5~8.0) | 08-03·03b S 2연속(하루 누적 +4.0) |
| U09 | 69~73 | 숨은 부채(09-06 JS 0줄) → 폭발 | 09-07 S(+3.0) |
| U10 | 74~79 | 시뮬레이션 세금 + 단일 첨탑 | 10-04 S(+4.0, 과정 최대 점프) |
| U10B | 80 | **평균 8.0으로 과정 최고**, 8h | 10B-03 2h에 129·102줄 셀 |
| U11 | 81~85 | 진입부터 8.5 유지 → 톱니 | 11-04 S(+3.0), 11-08 S(+2.5) |
| **U12 Part 2** | **86~87** | 43일 공백 뒤 재진입 → 마지막 React 첨탑 | 12-11 S, 12-12 실질 +4.0 |

### 1-3. 단원별 요약 통계

| 단원 | 일차 | 강의 수 | 평균 난이도 | 최고점(강의) | Severe (정규화 Δ≥+2.0) | Moderate (+1.5~<2.0) | 정성 절벽(Q) | ≥60줄 셀 | ≥100줄 셀 |
|---|---|---:|---:|---|---|---|---|---:|---:|
| Unit 01 | 1~ | 15 | **4.43** (과정 A만 4.00) | 7.5 (01-13 B) | 0 | 0 | 01-11 | 1 | 0 |
| Unit 02 | | 13 | **4.88** | 7.0 (02-09) | 0 | 02-06 | — | 1 | 0 |
| Unit 03 | 14~24 | 19 | **6.42** | 8.5 (03-15) | 03-07 | 03-10, 03-13b | 03-04·13c·14b·15 | 8 | 0 |
| Unit 04 | 25~29 | 11 | **5.45** | 7.5 (04-06) | 04-08 | 04-02, 04-06, 04-10 | 04-01 | 14 | 6 |
| Unit 05 | 30~ | 13 | **5.96** | 8.5 (05-11/12) | 05-07, 05-09 | 05-03 | 05-10·11·12 | 11 | 4 |
| Unit 06 | ~42 | 10 | **6.90** | 8.5 (06-05) | 06-05, 06-07 | 06-01, 06-03 | — | 15 | 5 |
| Unit 12 Part 1 | **43** | 4 | **4.50** | 5.0 (12-04) | 0 | 0 | 12-00~04(선수 역전) | — (노트북 없음) | — |
| Unit 07 | 53~55 | 6 | **6.42** | 8.5 (07-06) | 0 | 07-03, 07-05, 07-06 | 07-01·06 | 2 | 0 |
| Unit 08 | 56~68 | 17 | **6.97** | **9.5 (08-03b)** | 08-03, 08-03b | 08-06, 08-08, 08-13 | 08-14·15 | **35** | 5 |
| Unit 09 | 69~73 | 9 | **6.33** | 8.5 (09-04) | 09-07 | 09-03 | 09-06 | 7 | 3 |
| Unit 10 | 74~79 | 8 | **6.19** | 9.0 (10-04) | 10-04 | 10-06 | — | 6 | 1 |
| Unit 10B | 80 | 3 | **8.00** | 8.5 (10B-02/03) | 0 | 10B-02 | 10B-03 | 6 | 3 |
| Unit 11 | 81~85 | 8 | **7.12** | 9.0 (11-04) | 11-04, 11-08 | 0 | 11-01 | 22 | 7 |
| Unit 12 Part 2 | **86~87** | 8 | **6.69** | 8.5 (12-12) | 12-11 | 12-09 | 12-05·12 | — (HTML 블록 ≥60줄 3개) | — |
| **합계/평균** | | **144** | **6.07** | 9.5 | **13** | **19** | **22강** | **128** | **34** |

- **부분 평균**: 전반부(U01~06, 81강) **5.66** · 후반부 정규(U07~11, 51강) **6.75** · Unit 12 전체(12강) 5.96
- **Severe 13건**: 03-07, 04-08, 05-07, 05-09, 06-05, 06-07, 08-03, 08-03b, 09-07, 10-04, 11-04, 11-08, 12-11. 샤드가 기록한 원래 Δ로 세면 15건입니다(인덱스 대비인 06-01 +3.0, 11-01 +4.0 포함).
- **Moderate 19건**: 02-06, 03-10, 03-13b, 04-02, 04-06, 04-10, 05-03, 06-01, 06-03, 07-03, 07-05, 07-06, 08-06, 08-08, 08-13, 09-03, 10-06, 10B-02, 12-09
- **Wall-of-Code**: ≥60줄 **128셀**, ≥55줄 155셀, ≥100줄 **34셀**. 최대는 `06-07 nb c7` 274줄 · `05-12 nb c6` 270줄 · `05-11 nb c8` 242줄 · `06-03 nb c5` 230줄 · `11-04 nb c4` 199줄입니다. 그 밖에 HTML에서 안 보이는 숨김 셀이 6개(602줄, Unit 09·11), 웹 교재에 없는 ≥55줄 셀이 13개(Unit 04~06)입니다.

### 1-4. 미설명 선수지식 점프 (Unexplained Prerequisite Jumps) 집계

| 범위 | 샤드 원집계(문제 항목) | 그중 치명·높음 | 대표 항목 |
|---|---:|---:|---|
| U01~03 (샤드 1 §5) | 48 | 8 | **`async`/`await`(03-15, 최고)**, `importlib`, 클로저, `@classmethod`·적층(과정 A), 정규식 계단, `responses.create`(02-02), LangSmith 선사용 |
| U04~06 (샤드 2 §5) | 34 | 15(❌) | **클로저(04-06 → 설명은 06-08)**, 도구 호출 선사용(05-07), 리듀서 초기 입력·병렬 필수 규칙, 중첩 정규식 스캐너, 로컬 폴백 몽키패치 |
| U07~08 (샤드 3 §5) | 26 | 5(🔴) | **`yield`/컨텍스트 매니저(Part A 0건)**, "미들웨어" 개념 자체, 서브에이전트·TodoList·`jump_to` 선사용(03b) |
| U09~12 (샤드 4 §4) | 56 | 34(✗) | FastAPI 라우트·`/docs`, SSE 생산자, JS 전반, pytest 문법·fixture, `BaseChatModel` 서브클래싱, OTel, Docker 컨테이너(09-00) |
| **합계** | **164** | **62** | 중복을 합친 **핵심 갭 60개**와 각각의 프라이머 삽입 위치는 §4-A 지도에 있습니다 |

### 1-5. 단원 경계 7곳 직접 확인 결과 (원본 파일을 다시 열어 확인)

| 경계 | 정규화 Δ (실제 양쪽 점수) | 직접 확인한 증거 | 판정과 처방 |
|---|---|---|---|
| **03-16 → 04-01** | 7.5 → 4.0 = **−3.5** (샤드 2 기준점으로는 −1.0) | `web/pre-mid/unit-03/16-streamlit-rag-chatbot.html:210`은 "다음 Unit 04 …에서 이어집니다"라고만 씁니다. `notebooks/unit-04/01_single_call_vs_prompt_chaining.ipynb`에는 `from openai import OpenAI`/`responses.parse`가 4번 나오고, `web/pre-mid/unit-04/01-*.html`에는 `ChatOpenAI`/`LangChain` 언급이 **0번**입니다 | 수치상 절벽은 아닙니다. **패러다임 스윙(LangChain → 원시 SDK)을 설명하지 않는 것**이 문제입니다. 샤드 2 C-01의 SDK↔LangChain 1:1 대응표를 04-01 첫머리에 넣으세요(Wave 2 · P1-B) |
| **06-10 → 12-01~04 (43일차)** | 7.5 → 4.5 = **−3.0** (수치) / **실질적인 선수지식 역전** | `web/pre-mid/unit-06/10-*.html`과 `unit-06/index.html`에 **`unit-12` 링크 0개**. 43일차 브리지는 `web/pre-mid/reading-guide.html:183-190`에만 있습니다. `12-01`은 🌱 박스 0개이고 `L133-143`에 `import sqlite3` + `@app.post("/replan")` + `eval(...)`. `12-03:138`은 `uv run pytest -q`를 필수로 요구하고, `12-04`에는 pytest 11회·409 8회·SSE 6회, `12-02`에는 409가 11회 나옵니다 | **Q 절벽**입니다. §4-C의 43일차 패키지(🌱 가드, 43일차 예시 탭, pytest 대체 명령, 06-10 §4 링크 카드)를 적용하세요(Wave 1 · P0-B ⑧ + P0-E) |
| **06-10 → 07-01** | 7.5 → 6.0 = **−1.5** (샤드 3은 U06을 ≈5.0으로 보고 +1.0이라 적음) | `07-01` 노트북에 `conn.transaction` 6회(07-05 내용 선사용). `web/post-mid/reading-guide.html:54` 체크리스트는 async·리듀서·dev/holdout 3가지만 묻고 `yield`/컨텍스트 매니저는 없습니다 | 도메인 전환형입니다(Q). 미리 당겨 쓴 문법에 "🔮" 표시를 달고, reading-guide에 "후반부 파이썬 문법 브리지 6종"을 추가하세요(Wave 2 · P1-C) |
| **07-06 → 08-01** | 8.5 → 5.0 = **−3.5** (안도 구간) | `07-06 nb c7` 83줄(6단 들여쓰기) 재확인. `08-01` HTML `L275`·`L325`는 "수동 `while` 루프"인데 코드는 `range` 상한 루프입니다. 다만 `L410`이 상한을 둔 이유를 설명하므로 경미합니다 | 08-01은 문제없습니다. **07-06 쪽 절벽 완화가 핵심입니다**(Top 15 S6) |
| **08-16 → 09-01** | 8.0 → 5.5 = **−2.5** (샤드 4는 08-16 ≈6.0으로 추정) | `08-16 nb c5` 188줄 재확인. `web/post-mid/unit-09/index.html:203` "로컬 PostgreSQL 16 컨테이너(127.0.0.1:15432)" — Docker는 Unit 10-02/03에서 처음 배웁니다 | 09-01 자체는 매끄럽습니다. 09-00 L203에 "docker compose 한 줄만 실행" 각주를 다세요(P2) |
| **10-08 → 10B-01 → 11-01** | 6.0 → 7.0 = **+1.0**, 10B-03 8.5 → 11-01 8.5 = **0 (고원 유지)**, 인덱스 대비 +4.0 | `10-08` HTML `runs-on` **0회**(워크플로 YAML 원문 미노출 확인). `unit-10b/index.html:25,50`의 "Unit 08 수동 구현 ↔ deepagents" 대응표는 **훌륭한 다리**입니다. `11-01` 노트북 17셀·540줄, ≥55줄 셀 5개(c2 100, c4 63, c6 93, c8 114, c14 63). 11-01 HTML에는 10B-03 가짜 모델이나 덕타이핑으로 가는 역참조가 0개입니다 | 11-01은 **개념 계열 전환형 고원(Q)**입니다. 숨김 c6을 HTML로 승격하고, 덕타이핑 박스와 OTel 3단 그림을 넣으세요(Top 15 A2) |
| **11-08 → 12-05~12 (86일차)** | 7.5 → 6.5 = **−1.0** | `11-08`과 `unit-11/index.html`에 **`unit-12` 링크 0개**. `11-08:581` "멀티스테이지 `Dockerfile`" 오기 확인. `12-05`에 Part 1(01~04) 링크 0개, 복습 장치 없음. `@pytest.fixture`는 `12-05`에서 웹 교재 최초 등장(U09·U10 HTML 0회). `12-12:44` "Unit 09에서 `document.getElementById`까지 배웠더라도"인데 U09 HTML 10쪽 전체에서 `getElementById` **0회**. `09-09:319`의 "프레임워크 학습 자체를 목표로 삼기" 경고와 충돌합니다 | **Q 절벽 2개**(재진입, React 직행)입니다. §4-C의 86일차 패키지를 적용하세요(Wave 1 · P0-D ⑤ + P0-E, Wave 2 · P1-E) |
| (참고) 06-01~03 `time.sleep` | — | `notebooks/unit-06/01` 2곳, `02` 1곳, `03` 1곳으로 **4곳 확인**(04-05의 "async 안에서 `time.sleep` 금지"와 모순) | 30분이면 고칠 수 있는 Wave 1 · P0-B ① |

---

## 2. 전 과정 최고 난이도 급상승 Top 15 (우선순위순)

> **순위 기준**: ① 이탈 위험(체감 난이도의 절대값) × ② 점프 폭 × ③ 영향 범위(이후 강의로 전이되는가) × ④ 고치는 비용 대비 효과.
> **S-Tier (즉시 완화 필수)** 8건: 학습자가 **실행만 하고 이해를 포기**하는 지점이거나, 잘못된 개념을 심는 지점입니다.
> **A-Tier (강력 권장)** 7건: 강사가 라이브로 해설하지 않으면 다수가 막히는 지점입니다.
> 모든 처방은 **시수 불변**입니다. 시간을 옮겨야 하는 경우 같은 단원 안의 합계 0 재배분을 함께 적었습니다.

### 한눈에 보기

| 순위 | 등급 | 위치 | 점프 | 핵심 막힘 | 처방 핵심 | 예상 효과 |
|---|---|---|---|---|---|---|
| 1 | **S** | 08-03 → **08-03b** | 5.5 → 7.5 → **9.5** (Δ +2.0, +2.0 · 같은 57일차) | 미들웨어를 정의하지 않은 채 4h에 458줄 · 신규 개념 24개 · 선사용 6건 | 미들웨어 훅 지도 + 03b 2분할·재배치(옵션 A) | 9.5 → ~6.5 |
| 2 | **S** | 05-10 → 05-11 → **05-12** | 6.5 → 7.5 → **8.5 → 8.5** | 158·242·270줄 복붙 벽, 진짜 신규는 ~30줄 | `crag_lab` 모듈 + 증분 셀 + 리듀서 회수 | 8.5 → 5.8~6.5 |
| 3 | **S** | 10-03 → **10-04** | 5.0 → **9.0** (Δ **+4.0**, 과정 최대) | 백업 강의인데 첫 셀 159줄에 `BaseChatModel` 서브클래싱 | `fakes` 모듈 + 5셀 분할 + `pg_dump` 실물 경로 | Δ +4.0 → +2.0 |
| 4 | **S** | 11-03 → **11-04** | 6.0 → **9.0** (Δ +3.0) | 199줄 셀 + 핵심 방어선(부분 고유 인덱스) DDL이 화면에 없음 | DDL 게재 + 3줄 SQL 실험 + 4셀 분할 | Δ +3.0 → +1.5 |
| 5 | **S** | **03-15** (셀10) | 7.5 → **8.5** + **치명적 선수 역전** | 04-05에서야 배우는 `await`를 최상위에서 사용, LangSmith(U06)도 선사용 | 동기 `list_runs` + 폴링 헬퍼 + 5셀 분할 | 8.5 → ~7.0 |
| 6 | **S** | 07-04 → 07-05 → **07-06** | 5.5 → 7.0 → **8.5** (M 2연속, 질적 전환) | Part A에 0회 나온 `yield` + `async with` 6단 + `create_task`/`nonlocal` | "뚜껑 열기" 프라이머(동기 `get_schema_conn` 해부) | 8.5 → ~7.0 |
| 7 | **S** | 09-06 → **09-07** → 09-08 → … → **12-12** | 4.5 → **7.5** (Δ +3.0) / 12-12 **실질 +4.0** | "JS 강의"에 JS 0줄 → 바이트 디코딩 → React 19 + TS로 직행 | 09-06 실제 JS 랩 + JS 카드 10장 + 12-12 읽기 가이드 | 09-07 Δ → +1.5, 12-12 8.5 → 7.0 |
| 8 | **S** | 06-02 → **06-03** · 06-04 → **06-05** | 6.5 → 8.0 · 5.5 → **8.5** (Δ +3.0) | 05강 평가기를 03강에서 블랙박스로 선사용 + 9줄 중첩 정규식(웹 미수록) | 순서 교정 + 3단 노출 + 정답 하드코딩 제거 | 06-03 → 6.5, 06-05 → 6.3 |
| 9 | **A** | 05-06 → **05-07** | 4.5 → **7.5** (Δ +3.0) | 체크포인터 + **U08 도구 호출 선사용** + 타임 트래블, 신규 개념 13개 | 도구 없는 HITL 워밍업 + 거절 경로 셀 | 7.5 → 6.0 |
| 10 | **A** | 10B-03 → **11-01** | 8.5 → 8.5 (고원 유지, 인덱스 대비 +4.0) | 덕타이핑 가짜 클라이언트 + 숨김 함수 93줄 + OTel 3단 | 숨김 셀 승격 + 덕타이핑 박스 + OTel 그림 | 인덱스 대비 +4.0 → +2.5 |
| 11 | **A** | 09-02 → **09-03** → **09-04** | 6.0 → 7.5 → **8.5** | Hello World 없는 FastAPI, "SSE 강의"에 SSE 생산 코드 0줄, 107줄 셀 | FastAPI 0→1 + SSE 생산자 12줄 + 4셀 분할 | 09-04 8.5 → 7.5 |
| 12 | **A** | 04-05 → **04-06** (+ 04-10) | 6.0 → **7.5** (같은 27일차 오후) · 5.0 → 6.5 | 비동기 첫날 오후에 클로저·백오프·부분 재시도 / 191줄 개명 재작성 | 하룻밤 간격 + 클로저 다리 + 3단계 분해 | 04-06 → 6.3, 04-10 → 5.5 |
| 13 | **A** | 03-13 → **03-13b → 13c → 14 → 14b** | 6.5 → **8.0** 고원 5강 | BM25 수식 + 정규식 토크나이저 + RRF, 81/89/84줄 셀, 13c·14b 각 2h | 손계산 워밍업 + 지표 모듈 + 시수 재배분 | 고원 → 6.5~7.0 |
| 14 | **A** | **Unit 12 Part 1(43일차) · Part 2 진입(86일차)** | 수치로는 휴지기 / 실질 선수 역전 | 아직 배우지 않은 REST·409·pytest·TS로 EARS·AGENTS.md를 가르침, 43일 공백 뒤 복습 0 | 🌱 가드 + 43일차 예시 탭 + pytest 대체 + 복습 카드 | 43·86일차 이탈 위험 제거 |
| 15 | **A** | 01-10 → **01-11** → (과정 A) **02-07** | 5.5 → 6.5 (신규 개념 **20개**) | 동적 임포트·클로저·5종 브리지 압축, "12~13강 생략 가능" 약속 위반 | 01-11 2분할 + 진짜 파일 import + 브리지 4종 추가 | 과정 A 공백 제거 |

---

### 🟥 S1. `08-03 → 08-03b` — 과정 최고점 (9.5) · "미들웨어"를 정의하지 않은 채 4시간에 458줄

**① 정확한 위치**
- `notebooks/unit-08/03_toolnode_and_create_agent.ipynb nb c9`(73줄, HTML `In [5]` `web/post-mid/unit-08/03-*.html:268`): `ModelFallbackMiddleware` + `ToolRetryMiddleware`(인자 6개) + `@wrap_tool_call def handle_domain_tool_error(request, handler)`. `nb c5`(71줄)에는 3가지 방식의 대조가 한 셀에 들어 있습니다. 실습 미션 `html:456`은 `run_limit`을 바꾸라고 하는데, 실습 셀 `nb c13`에는 해당 미들웨어가 없습니다.
- `notebooks/unit-08/03b_agentic_workflows_5stages_with_create_agent.ipynb`: `nb c1` 65줄(아직 쓰지 않는 import 5종) · `c3` 77줄(Chaining, `response_format`→`structured_response`) · `c5` 75줄(Routing, `request.override`, `fast_llm`과 `deep_llm`이 **둘 다 `gpt-4o-mini`**) · `c7` 71줄(Parallel, 음성 대조군 `try/raise AssertionError/except`) · `c9` 68줄(Orchestrator: `@tool` 서브에이전트 = **08-11 선사용**, `TodoListMiddleware` = **Unit 10B 선사용**) · `c11` 85줄(Evaluator: `@after_model(can_jump_to=["model"])`·`jump_to` = **08-14 선사용**, "after_* 역순 실행" 규칙, **시스템 프롬프트로 실패를 연출**)
- `web/post-mid/unit-08/03b-*.html:30-34`(설계 기준은 탁월), `:642`(연출 사실을 밝히지 않음), `:649`. `web/post-mid/unit-08/index.html:177-181`(4h 배정, 08-03과 같은 57일차)

**② 점프와 막힘 현상**: `08-02 5.5 → 08-03 7.5 (Δ +2.0) → 08-03b 9.5 (Δ +2.0) → 08-04 5.5 (Δ −4.0)`. **같은 날 누적 +4.0**입니다. 03b는 114.5줄/h로 Unit 07~08 평균(~50줄/h)의 2.3배이고, ≥55줄 셀이 6개(실습 셀을 뺀 전부), 신규 개념은 24개(시간당 6개)입니다. 학습자는 오전에 "미들웨어"라는 단어를 처음 듣고, 오후에는 `request.override`·`write_todos`(자동 주입이라는 사실을 모르는 도구)·`jump_to`·역순 실행을 한꺼번에 만납니다. **4시간째에는 대부분 실행만 하고 이해를 포기합니다.** 그리고 04~16강 HTML 어디에도 "03b" 역참조가 없어서(grep 0건) 다시 이어 붙일 기회도 없습니다. Unit 04(11개 노트북)에서 똑같은 5가지 패턴을 배웠는데도 03b는 그것을 언급하지 않습니다.

**③ 완화 처방 (Actionable Smoothing Blueprint)**
1. **[콜아웃 · 0.5일] "미들웨어 훅 지도" 1장 신설**: 08-03의 2-2절 앞에 두고, `unit-08/index.html`에도 고정 섹션으로 둡니다. 에이전트 1회 실행 타임라인 위에 6개 훅(`before_agent`→`before_model`→`wrap_model_call`→`after_model`(역순)→`wrap_tool_call`→`after_agent`)을 표와 SVG로 배치하고, 각 훅의 시그니처(`(request, handler)` vs `(state, runtime)`)와 첫 등장 강의를 적습니다(원표: §3 Unit 08 원문 4-5 ③-1). 이후 모든 미들웨어 코드 옆에 "🗺️ 훅 지도 ③" 같은 앵커를 답니다.
2. **[워밍업 미니 셀 · 08-03 c9 앞] 양파 모델 10줄**
   ```python
   def real_tool(req):                       # 가장 안쪽: 실제 도구 실행
       return f"[도구 결과] {req}"
   def wrap_tool_call(req, handler):         # 바깥 껍질 = 미들웨어
       print("① 들어가기 전: 로그·입력 검증")
       result = handler(req)                 # ② handler를 부르면 안쪽(실제 도구)으로 들어감
       print("③ 나온 뒤: 결과 후처리·재시도 판단")
       return result
   print(wrap_tool_call("주문 ORD-1001 조회", real_tool))
   ```
3. **[셀 분할] 08-03 c9(73줄) → 3셀**(각 ~25줄): (a) `ModelFallbackMiddleware` 단독 + 주석 "일부러 없는 모델명 `gpt-4o-invalid-primary`로 1차 실패를 만듭니다" (b) `ToolRetryMiddleware` 단독 + 재시도 횟수 출력 (c) `@wrap_tool_call` 단독. 그리고 `html:456`의 실습 미션을 c11 대상으로 고칩니다.
4. **[구조 · 옵션 A 권장, 1.5일] 03b를 2분할하고 재배치**
   | 새 강의 | 위치·시수 | 담는 셀 |
   |---|---|---|
   | **08-03b-1 미들웨어 지도 + Chaining·Routing** | 08-03 직후 · 4h(그대로) | 훅 지도 + Unit 04-01~04 복습 박스 + c3 + c5(`fast_llm`을 실제로 다른 모델로 바꾸거나 "모델 교체 자리" 주석) |
   | **08-12b 조합 패턴: Parallel·Orchestrator** | 08-12 직후 · 3h | c7 + c9(08-11 서브에이전트를 배운 뒤라 "c9 = 08-11 패턴의 다중 워커판"으로 설명할 수 있음, `TodoListMiddleware`는 "10B 예고" 콜아웃으로 격하) |
   | **08-15 확장: GEV 구현 2방식** | 08-15 · 4h → 6h | c11을 "방식 2: `@after_model` 미들웨어판"으로 편입(08-14에서 `jump_to`를 배운 뒤) |
   **합계 0 재배분(Unit 08 104h 유지)**: 08-04 8→6.5h(−1.5), 08-05 8→6.5h(−1.5), 08-10 8→7h(−1), 08-12 6→5h(−1), 08-13 12→11h(−1) / 08-12b +3h, 08-14 4→5h(+1), 08-15 4→6h(+2) = **0**. 옵션 A가 어려우면 **옵션 B**(03b를 8h로 늘리고 08-04/05를 각 6h로)나 **옵션 C**(파일 순서만 바꿔 08-16 뒤 "통합 복습 캡스톤"으로, 0.3일, 추정 9.5→7.0)를 쓰세요.
5. **[브리지 표] Unit 04 ↔ 03b 대응표 5행**: `04-01 체이닝 ↔ c3`, `04-03 라우팅 ↔ c5`, `04-06 병렬화 ↔ c7`, `04-07~08 오케스트레이터 ↔ c9`, `04-09 평가자–최적화 ↔ c11`. 그리고 한 줄 프레이밍 "Unit 04에서 손으로 짠 것을 `create_agent`가 어떻게 흡수하는가"를 붙입니다.
6. **[공통 P0] 어느 옵션이든 필수**: `html:642`에 "※ 시스템 프롬프트로 첫 초안이 일부러 불완전하게 나오도록 유도했습니다(평가기 동작을 결정론적으로 보여 주기 위한 연출)"를 추가합니다. c1의 import는 쓰는 셀로 나눠 옮기고, c7의 음성 대조군은 `assert_rejects_empty_reports()` 헬퍼와 주석 3줄로 바꿉니다. c11의 제너레이터 식 2개는 `current_turn_messages()`·`latest_tool_json()` 헬퍼로 바꾸고, 역참조 링크("↩️ 03b ④에서 처음 보았던 패턴")를 `08-11 html:407`·`08-14 html:371`·`08-15 html:320`에 답니다.

---

### 🟥 S2. `05-10 → 05-11 → 05-12` — 과정 최악의 복붙 벽 (158 · 242 · 270줄)

**① 정확한 위치**
- `notebooks/unit-05/10_evidence_grading_node.ipynb nb c4`(75줄: 09강 `resolve_target_version`을 **중첩 삼항식으로 재작성**, L16-19 + 14필드 State), `nb c6`(158줄: 체인 3개 L5-56, **L70 `similarity_search(..., k=2)`로 09강 필터를 의도적으로 끔**, `grade_docs_node` L78-148)
- `notebooks/unit-05/11_query_rewrite_and_retry.ipynb nb c6`(92줄: **3번째 복제**), **`nb c8`(242줄)**: L8-28 20필드 `RetryRAGState`, L31-96 체인 4개 재선언, **L121 `prev_filtered = list(state.get("filtered_docs", []))`, L123 `logs = list(...)` 수동 누적**, L99-112 1차(k=2 무필터)와 2차(k=5+필터)가 **동시에 바뀜**(교란 변수)
- `notebooks/unit-05/12_abstain_node_and_full_crag.ipynb nb c4`(81줄: **4번째 복제**), **`nb c6`(270줄 · 과정 2위)**: 진짜 신규는 L226-235 `abstain_response`, L198-223 출처 덧붙이기, L94-110 `AMBIGUOUS` 이중 검색뿐(~30줄)
- 같은 함수가 `notebooks/unit-06/07_baseline_lcel_vs_langgraph.ipynb nb c7`(274줄, **6번째 복제**)과 `apps/unit-05/01_langgraph_rag_app.py:72`에도 있습니다

**② 점프와 막힘 현상**: `05-08 4.5 → 05-09 6.5 → 05-10 7.5 → 05-11 8.5 → 05-12 8.5`. **단원 안에서 4연속 상승, 누적 +4.0**입니다. 11강과 12강의 차이를 찾으려면 **512줄을 눈으로 diff**해야 합니다. 05-03에서 배운 커스텀 리듀서(`append_unique`)를 버리고 수동 병합을 하니, 학습자는 "리듀서는 시험용이고 실전에선 안 쓴다"는 잘못된 교훈을 얻습니다. 정확한 방문 경로 리스트에 거는 하드 `assert`(11 c10·c14, 12 c8)는 LLM 출력이 조금만 흔들려도 이후 셀을 전부 멈춥니다.

**③ 완화 처방**
1. **[공용 모듈 · Wave 0] `src/langchain_lecture/crag_lab.py` 신설**: `resolve_target_version`, `QueryTarget`, `GradeDocument`, `EvidenceSufficiency`, `RewrittenQuery`, `_doc_key`, `merge_unique_docs`, `make_chains(llm)`, `make_init_state()`, `build_crag_graph(vs, llm, variant=)`. 09강에서 한 번 정본을 보여 준 뒤 10~12강·06-07·앱은 **import만** 합니다(노트북에는 "09강에서 만든 함수를 모듈로 옮겼습니다" 1줄).
2. **[셀 분할 · 증분(diff) 셀 원칙] 05-11 c8(242줄) → 4~5셀(~65줄)**
   ```python
   # [셀 8-1] "03강 리듀서를 꺼낼 시간" — 상태만 재정의 (20줄)
   class RetryRAGState(CRAGBaseState):          # crag_lab의 10강 상태를 상속
       search_query: str
       retry_count: int
       filtered_docs: Annotated[list[Document], merge_unique_docs]  # ← 05-03 커스텀 리듀서!
       grade_logs: Annotated[list[dict], operator.add]
       round_pages: Annotated[list[dict], operator.add]
   # → grade_docs_node는 "이번 라운드 통과분"만 반환하면 엔진이 알아서 병합합니다
   ```
   [8-2] `rewrite_query_node`(15줄) + 단독 호출 테스트 2줄 → [8-3] `retrieve_node` 2차 분기 diff(15줄) → [8-4] 라우터 + `add_edge("rewrite_query","retrieve")`(15줄) → [8-5] (선택) **교란 제거 실험(ablation)**: (a) 원 질문+필터+k=5 (b) 재작성+무필터+k=2 (c) 재작성+필터+k=5, 각각 3쪽 회수 여부를 표로 → 06-08의 단일 변수 원칙과 연결합니다.
3. **05-12 c6(270줄) → 신규 4가지만**: `abstain_response`(12줄) / 라우터 3분기 diff(10줄) / `generate` 출처 표기 변경(20줄) / `AMBIGUOUS` 이중 검색 diff(15줄). 셀 상단에 **"11강 → 12강 변경점 4가지" 체크리스트** md를 둡니다. 05-12의 보류 문자열에는 "Unit 06에서 자동 채점하면 메타데이터가 섞여 실패합니다 → 06-05/07에서 `abstain_metadata`로 분리" 예고 주석을 답니다.
4. **05-10 c6(158줄) → 4셀**: 체인 3개(각각 샘플 `.invoke` 1회, 50줄) / `grade_one_doc(doc, state)` 순수 헬퍼(30줄) / `grade_docs_node`(35줄) / 빌드(15줄). "필터 OFF" 이유는 md "실험 설계 메모" 박스로 올립니다.
5. **[assert 정책]** 방문 경로·답변 부분문자열 `assert` → `soft_check(cond, msg)`로 바꾸고 일치율 n/N을 출력합니다(§4-B 공통 원칙).
6. 시수 변화 없음(코드 양이 줄어서 오히려 여유가 생김). **예상: 05-11 8.5 → 6.5, 05-12 8.5 → 5.8.**

---

### 🟥 S3. `10-03 → 10-04` — 과정 최대 점프 (Δ +4.0) · "백업 강의 안의 에이전트 공학 수업"

**① 정확한 위치**: `web/post-mid/unit-10/04-db-backup-restore-and-restart-drill.html:47`(CODE#1 **159줄** = `notebooks/unit-10/04_db_backup_restore_and_restart_drill.ipynb nb c1`): 임포트 + URI 헬퍼 + `class DeterministicBackupDrillModel(BaseChatModel)`(`_llm_type`, `bind_tools`→`model_copy(update=...)`, `_generate`→`ChatResult(generations=[ChatGeneration(...)])`) + 중첩 `@tool` 팩토리(`FOR UPDATE`·`INSERT ... RETURNING`·`conn.transaction()`) + 시딩 + HITL 정지. `:222`(82줄, `nb c3`, 재귀 지문 함수), `:318`(`pg_dump`가 **문자열 상수로 출력만 됨**), `:460`(`TRUNCATE ... RESTART IDENTITY`, `setval(pg_get_serial_sequence)`)

**② 점프와 막힘 현상**: `10-03 5.0 → 10-04 9.0 (Δ +4.0)` 다음 `10-05 5.0 (Δ −4.0)`. 학습 목표는 "백업·복원 드릴"인데 인지 부하의 약 60%가 **과정 어디서도 정식으로 가르친 적 없는 `BaseChatModel` 서브클래싱**(웹 페이지 0회)입니다. 가장 쉬운 방식인 `GenericFakeChatModel` + `bind_tools→self`(10B-03 L327, 5줄)는 **가장 늦게** 나옵니다. 실무 도구(`pg_dump`/`pg_restore`)는 실행하지 않고 psycopg 바이너리 `COPY`로 백업하니, 교재 도구와 실무 도구가 서로 다릅니다.

**③ 완화 처방**
1. **[워밍업 미니 셀 · 10-04 1절 앞] 가짜 채팅 모델 최소형 6줄** (10B-03 방식을 앞당김)
   ```python
   from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
   from langchain_core.messages import AIMessage
   class ScriptedChatModel(GenericFakeChatModel):
       def bind_tools(self, tools, **kw):   # create_agent가 내부에서 부르는 메서드 → 도구 목록은 무시
           return self                      # 대본대로만 답하는 '배우' (API 비용 $0, 100% 결정론)
   model = ScriptedChatModel(messages=iter([AIMessage(content="", tool_calls=[{"name": "execute_refund_ticket", "args": {"order_id": "ORD-2026-1001"}, "id": "c1", "type": "tool_call"}]), AIMessage(content="완료")]))
   ```
2. **[공용 모듈 · Wave 0] `langchain_lecture.fakes`**: `ScriptedChatModel`(위 방식) + 규칙 기반 `RuleChatModel`. 에이전트 팩토리도 헬퍼(`build_drill_agent(SCHEMA, saver)`)로 옮깁니다. 10-04에서 **처음 한 번만** 설명하고 10B-03·11-04·앱은 import합니다.
3. **[셀 분할] CODE#1 159줄 → 5셀**: ① 경로·스키마 준비 ② 시드 + 이미 처리된 환불 1건 ③ (헬퍼 1줄) HITL 대기 체크포인트 생성 ④ `SELECT thread_id, checkpoint_id FROM checkpoints`로 "체크포인트 테이블에 무엇이 들어 있나" 관찰 ⑤ 기준선 출력
4. **[코드 단순화] `pg_dump` 실물 실행을 주 경로로**: `subprocess.run(["docker","exec","care-pgvector-db","pg_dump","-U",...,"-Fc","-n",SOURCE_SCHEMA,"tossbank_llm"], stdout=f)` → `pg_restore --schema=...`로 복구. 바이너리 `COPY` 방식은 "단일 트랜잭션 스냅샷 원리 (선택 심화)"로 내립니다. Docker가 없는 환경에는 `shutil.which("docker")` 스킵 가드를 둡니다.
5. **[실패 우선 2셀] `setval` 함정**: 복원 직후 INSERT → `UniqueViolation`을 **일부러 터뜨린** 다음 `setval(pg_get_serial_sequence(...))`로 고칩니다.
6. 시수는 6h 그대로입니다(가짜 모델을 걷어 낸 만큼 실습 여유가 생김). **예상: Δ +4.0 → +2.0.**

---

### 🟥 S4. `11-03 → 11-04` — 199줄 단일 셀 + 화면에 없는 핵심 방어선

**① 정확한 위치**: `web/post-mid/unit-11/04-approval-order-and-db-side-effect-audit.html:146`(**199줄**, `notebooks/unit-11/04_approval_order_and_db_side_effect_audit.ipynb nb c4`: 기준 궤적 + `DeterministicAuditChatModel(BaseChatModel)`(세 번째로 다시 만든 가짜 모델) + 3변형 에이전트 팩토리 + 실행 러너), `:46`(86줄, `nb c2`), `:443`(75줄, `nb c10`). 강의 결론의 근거인 DDL은 `src/langchain_lecture/post_mid_db.py:96-103`에만 있습니다:
```sql
CREATE UNIQUE INDEX IF NOT EXISTS uq_active_refund_per_order
    ON service_tickets(order_id)
    WHERE ticket_type = 'REFUND' AND ticket_status IN ('PENDING_APPROVAL', 'APPROVED');
```
11-04 HTML에서 `CREATE UNIQUE INDEX`는 **0회**입니다. 이 인덱스는 07-01에서 이름만 소개되고(`pg_indexes` 조회 1회) 위반 장면은 7개 단원 뒤인 이곳에서 처음 나옵니다.

**② 점프와 막힘 현상**: `11-03 6.0 → 11-04 9.0 (Δ +3.0)`. 199줄은 한 화면에서 구조를 파악할 수 있는 한계의 4배를 넘습니다. `UniqueViolation`이 **마법처럼** 발생하고, "부분(partial)" 인덱스의 `WHERE` 조건(활성 환불만 유일)이라는 핵심 개념이 전달되지 않습니다.

**③ 완화 처방**
1. **[개념 브리지 · 1절] DDL 원문 게재 + 3줄 SQL 실험** (07-01·07-05에도 같은 실험을 넣어 7개 단원의 공백을 메움, §4-A #41)
   ```sql
   -- 같은 주문에 REJECTED 환불은 여러 건 허용, '활성'(PENDING_APPROVAL/APPROVED) 환불은 1건만!
   INSERT INTO service_tickets(order_id, user_id, ticket_type, ticket_status, reason)
     SELECT 'ORD-2026-1001', user_id, 'REFUND', 'REJECTED', '실습' FROM orders WHERE order_id='ORD-2026-1001';         -- ✅ 통과
   INSERT ... 'PENDING_APPROVAL' ...;   -- ✅ 통과 (첫 활성 환불)
   INSERT ... 'PENDING_APPROVAL' ...;   -- ❌ UniqueViolation: uq_active_refund_per_order
   ```
   트랜잭션 안에서 실행하고 마지막에 롤백해 시드 데이터를 보존합니다.
2. **[셀 분할] 199줄 → 4셀**: ① `REFERENCE_REFUND_TRAJ`(28줄) ② 가짜 모델(`from langchain_lecture.fakes import ...`로 3줄) ③ `build_refund_audit_agent`(52줄, 변형 3종을 먼저 표로 요약) ④ `execute_hitl_audit_run`(50줄)
3. **[연결 박스]** 11-04 도입부에 "이 강의의 가짜 모델은 10-04·10B-03과 같은 원리입니다(대본 배우)"를 넣습니다.
4. `nb c2`(86줄)는 3셀(스키마 초기화 / 인덱스 조회 / 스냅샷 헬퍼)로 나눕니다. **예상: Δ +3.0 → +1.5.**

---

### 🟥 S5. `03-15 (셀10)` — 치명적 선수지식 역전: Unit 04-05보다 먼저 쓰는 최상위 `await`

**① 정확한 위치**: `notebooks/unit-03/15_three_caches_and_first_trace.ipynb nb c9 (셀10)`, `.ipynb` 파일 줄 `L357-440`(**84줄**), **`L416 page = await ls_client.runs.query(...)`**. `web/pre-mid/unit-03/15-three-caches-and-first-trace.html:170`(PRE 84줄, **페이지 어디에도 async/await 설명 없음**). 모순되는 문서: `web/pre-mid/unit-03/index.html:227`("동기 `Client.list_runs()` 첫 Trace 해부"), `web/pre-mid/reading-guide.html:34`("선수지식 역전 없는 단계별 심화 … async/await 입문은 독립 레슨"). 셀8의 `SimpleNamespace` 모킹도 설명이 없습니다.

**② 점프와 막힘 현상**: `03-14b 7.5 → 03-15 8.5 (+1.0)`인데, `async`는 Unit 04-05(약 10일 뒤)에, LangSmith Trace 구조는 Unit 06에 배웁니다. 한 셀에 9가지 작업(세션 → 색인 → 체인 → `uuid` → `tracing_context` → `wait_for_all_tracers` → **최상위 `await` 폴링** → `next(genexpr)` → 출력)이 들어 있습니다. 학습자가 이 코드를 `.py` 앱으로 옮기면 **즉시 `SyntaxError`**가 납니다. 파일명 `01-11 …_async_intro`인데 async 내용이 0줄이라, 그 공백이 여기서 터집니다.

**③ 완화 처방**
1. **[코드 단순화 · 권장] 동기 API로 교체해 목차와 맞춤**
   ```python
   from langsmith import Client
   def fetch_trace_tree(run_id, project, retries=8, wait=1.2):
       """클라우드 수집에 몇 초 걸리므로 재시도합니다."""
       for _ in range(retries):
           runs = list(Client().list_runs(project_name=project, trace_id=run_id))
           if runs: return runs
           time.sleep(wait)                     # 동기 코드이므로 time.sleep이 맞습니다
       return []
   ```
2. **[셀 분할] 84줄 → 5셀**: 색인 → 체인 → 추적 실행 → Trace 조회(헬퍼 1줄) → 결과 해석
3. **[주제 분리]** 15강은 "3종 캐시"(실측, 캐시 키, 세션 격리)로 좁힙니다. Trace 해부는 **06-01 도입 실습**으로 옮기거나 "미리 보기(선택)"로 표시합니다.
4. **[대안] async를 유지한다면** 셀10 위에 6줄 브리지와 경고 박스를 둡니다: "`async def` = 기다릴 수 있는 함수, `await` = 여기서 잠깐 양보 / **주피터 전용 문법**, `.py` 앱에서는 `asyncio.run(...)` 필요 / 정식 학습은 Unit 04-05".
5. 시수 변화 없음. **예상: 8.5 → ~7.0**, reading-guide "선수지식 역전 없음" 약속 회복.

---

### 🟥 S6. `07-04 → 07-05 → 07-06` — SQL 의미론에서 파이썬 실행 모델로 넘어가는 질적 절벽

**① 정확한 위치**
- `notebooks/unit-07/05_transactions_commit_rollback_isolation.ipynb nb c9`(43줄): `FOR UPDATE` "효과"를 **이미 `REFUND_PENDING`인 주문을 순차로 다시 호출**해서 보여 줍니다. 그래서 출력은 행 잠금이 아니라 **상태 검사(멱등성)의 효과**입니다(잘못된 인과). 부분 고유 인덱스는 언급도 없습니다. 개념 17종(ACID·SAVEPOINT·격리 수준·Dirty Read·Lost Update·데드락…).
- `notebooks/unit-07/06_async_psycopg_pool_and_session_lifecycle.ipynb nb c3`(56줄, 들여쓰기 5단: `async def` 안의 `async def` 하트비트 + `nonlocal` + `create_task` + `gather` + 최상위 `await`), `nb c5`(`open=False` + `async with` + `await pool.open(wait=True)`가 모순처럼 보이는 순서), **`nb c7`(83줄, 들여쓰기 6단: `@asynccontextmanager` → `async with pool.connection()` → `try` → `async with aconn.transaction()` → `yield aconn` → `except/finally`)**. HTML `Cell 4 L76`, `Cell 8 L241`. `nb c6`의 `get_db_conn(pool, lifecycle_log)`는 Unit 09 `Depends(get_db_conn)`와 **시그니처가 다릅니다**(md는 "그대로 사용"이라고 씀).
- 놓친 다리: `src/langchain_lecture/post_mid_db.py:246-259`의 동기 `@contextmanager get_schema_conn`(`yield conn` + `finally: conn.close()`). 학습자는 07-01~05 내내 이것을 `with get_schema_conn(SCHEMA) as conn:`으로 수십 번 썼습니다. 바로 아래 `:262-277`이 같은 모양의 비동기판입니다.

**② 점프와 막힘 현상**: `07-04 5.5 → 07-05 7.0 (+1.5) → 07-06 8.5 (+1.5)`. M이 2번 연속이고, 07-06은 **질적 전환**입니다. Part A 66개 노트북에 `yield`·`contextmanager`는 **0회**입니다. `yield aconn` 한 줄을 이해하려면 이벤트 루프 → 풀 → 커넥션 → 트랜잭션 → 제너레이터 일시정지라는 **5개 실행 계층**을 동시에 머리에 올려야 합니다. `async`와 `yield`를 동시에 처음 만나면 **무엇 때문에 이해가 안 되는지조차 구분할 수 없습니다.**

**③ 완화 처방**
1. **[워밍업 미니 셀 · 07-06 첫 실습 앞] "뚜껑 열기" 프라이머 (DB도 async도 없이)**
   ```python
   import inspect
   from langchain_lecture.post_mid_db import get_schema_conn
   print(inspect.getsource(get_schema_conn))      # 01~05강에서 수십 번 쓴 그 도구의 정체!

   from contextlib import contextmanager
   @contextmanager
   def borrow_umbrella():
       print("① 우산 대여")              # with 블록에 들어가기 전
       try:
           yield "☂️"                    # ② 여기서 멈추고 with 본문에 값을 건넴
       finally:
           print("③ 우산 반납")          # with가 끝나면(예외가 나도) 이어서 실행
   with borrow_umbrella() as u:
       print("   비 오는 길 걷기", u)
   ```
   그다음 **줄 단위 대조표**를 둡니다: `def`→`async def`, `with`→`async with`, `conn.close()`→`await pool.close()`(`post_mid_db.py:246-259` ↔ `:262-277`).
2. **[셀 분할] c3(56줄) → 3셀**: (a) DB 없는 하트비트(`create_task`+`nonlocal`+`asyncio.sleep`, 15줄) (b) 동기 `pg_sleep`×5 → 하트비트 0회(15줄) (c) 비동기 풀 + `gather` → 하트비트 증가(20줄, 내부 함수를 셀 최상위로 올려 들여쓰기 3단 이하)
3. **[셀 분할] c7(83줄) → 3셀**: (a) `get_db_conn` 정의(**Unit 09와 같은 시그니처**, 로그는 별도 `print`) (b) 시나리오 A 예외·롤백 (c) 시나리오 B 정상·커밋 + 검증. c5에는 "`open=False` = 생성자가 몰래 열지 못하게 / `open(wait=True)` = 최소 연결이 준비될 때까지 대기" 주석을 답니다.
4. **[07-05 실험 교정] 잠금 대기를 눈으로 보는 20줄**: 세션 A가 `SELECT ... FOR UPDATE`로 잠근 동안 세션 B가 `SET LOCAL lock_timeout='500ms'` 상태에서 같은 행을 요청하면 `psycopg.errors.LockNotAvailable`이 납니다. 그리고 "따닥 중복 클릭 3중 방어" 비교표(상태 검사 / `FOR UPDATE` / 부분 고유 인덱스)를 둡니다.
5. **[선수 체크리스트]** `web/post-mid/reading-guide.html:54` 아래에 "후반부 파이썬 문법 브리지 6종"(컨텍스트 매니저와 `yield` · 클로저/`nonlocal`/늦은 바인딩 · 인자를 받는 데코레이터 · `@dataclass` · `Annotated`/`Literal`/`Generic` · 주피터 최상위 `await`)을 넣고 `notebooks/unit-07/00_python_bridge.ipynb`(신설)로 연결합니다.
6. **합계 0 재배분(Unit 07 24h 유지)**: 07-02 −0.5h, 07-04 −0.5h → 07-06 4→5h. **예상: 07-06 8.5 → ~7.0.**

---

### 🟥 S7. `09-06 → 09-07 → 09-08 ⋯ 12-12` — JS를 직접 써 보지 않은 프론트엔드 교육과 React 직행

**① 정확한 위치**
- `web/post-mid/unit-09/06-web-dom-events-and-state-rendering.html:23`(제목 "HTML · CSS · JavaScript 이벤트") — 본문 코드 블록 5개가 **전부 Python**(`L41, L102, L134, L167, L202`). `const`·`document.`·`getElementById`는 0회입니다.
- `07-fetch-sse-stream-reader-and-error-ui.html:80`: JS는 Python이 출력한 `apps/unit-09/static/index.html L236-248/261-271` 발췌로만 나옵니다(구조분해·`await`·`while(true)`·화살표 함수 무해설). `L169`(39줄 `BrowserStyleSSEReader`), `L244`(75줄 `mini_sse_app`, `nb c7`)에서 바이트 단위 UTF-8(`0xed 0x99 0x98`)과 증분 디코더를 동시에 다룹니다.
- `08-hitl-approval-card-and-end-to-end-ui.html`: **숨김 `nb c5` 139줄 `CareWebConsoleDriver`**(JS 콘솔을 Python으로 다시 구현), 실제 브라우저와 uvicorn은 마지막 미션 1줄(`:335`)뿐입니다.
- `web/post-mid/unit-12/12-daypilot-react-frontend-and-browser-e2e.html:42`(5행 "5분 입문 사전"), **`:44`("Unit 09에서 바닐라 JS(`document.getElementById`)까지만 배웠더라도" — U09 HTML 10쪽 전체 0회로 직접 확인)**, `:123`(56줄 `client.ts`), `:187`(45줄 `App.tsx`). 실제 프론트는 약 1,295줄(React ^19, Vite ^6, TS ^5.7, Tailwind ^3.4). `web/post-mid/unit-09/09-*.html:319`("프레임워크 학습 자체를 목표로 삼지 말라 · 353줄 바닐라 재사용")와 충돌합니다.

**② 점프와 막힘 현상**: `09-06 4.5 → 09-07 7.5 (Δ +3.0)`. 09-06은 **숨은 부채**입니다. 쉬워 보이지만 "언어 문법 + 바이트 인코딩 + 프레이밍" 3중 부하를 07강으로 넘깁니다. 학습자는 **브라우저 콘솔에 JS 한 줄도 쳐 보지 않은 채** Unit 09를 마치고, 87일차 `12-12`(`12-11 7.5 → 8.5`, **실질 +4.0**, 신규 개념 16개, 2h)에서 JSX·훅 3종·TS 제네릭·`Promise.all`·Vite·Tailwind를 만납니다. Node 설치와 `npm run dev` 안내는 본문에 없습니다(README에만 있음).

**③ 완화 처방**
1. **[09-06 · 5h 중 2h를 실제 JS 랩으로] `apps/unit-09/static/lab06.html`(약 40줄) 신설** → DevTools 콘솔에서 직접 실행
   ```html
   <button id="btn" type="button">승인</button><div id="out"></div>
   <script>
     const tickets = [{ id: "ORD-1001", title: "반품", status: "PENDING" }];
     document.getElementById("btn").addEventListener("click", () => {
       const next = tickets.map(t => t.id === "ORD-1001" ? { ...t, status: "APPROVED" } : t);
       document.getElementById("out").textContent = JSON.stringify(next);
     });
   </script>
   ```
   06강에 이미 있는 Python `{**item, ...}` 셀과 JS `{ ...t, ... }`를 **나란히 대조**합니다(기존 Python 셀 2개는 유지).
2. **[07강 앞 콜아웃] "JS 문법 10개 카드"**: `const/let`, 화살표 함수, 템플릿 리터럴, 구조분해, `async/await`, `try/catch/finally`, `fetch`, `resp.ok`, `JSON.parse`, `.catch(()=>{})`. 각각 1줄 예시와 Python 대응을 적습니다.
3. **[07강 분리]** UTF-8 멀티바이트 개념 → `TextDecoder({stream:true})` JS 3줄 → Python 미러는 "선택 심화"로 내립니다.
4. **[08강]** 숨김 c5를 HTML로 꺼내고 **"메서드 ↔ `index.html` 함수" 1:1 표**(`click_send`↔`sendChat L205`, `restore_thread_state`↔`restoreThreadState L316` …)를 붙입니다. uvicorn과 실제 브라우저 실습은 **2절로 끌어올리고**, `Object.freeze`를 뺀 버전에서 스레드를 바꾸며 승인하면 엉뚱한 스레드로 `/resume`이 나가는 **버그 재현 셀**을 추가합니다.
5. **[12-12 "React 읽기 가이드"]** `:44` 전제 문장을 "Unit 09에서는 JS를 발췌로만 읽었으므로, 오늘 목표는 *쓰기*가 아니라 *읽고 지시하기*입니다"로 정정합니다. **0단계 환경 박스**(`node --version` ≥20 → `npm install && npm run dev` → `:5173`, 실패 증상 3가지: CORS·포트 충돌·`node_modules` 없음), **TSX 해독 10줄 사전**(props = 함수 인자, `useState` ≈ `st.session_state`, `useEffect(fn,[deps])` = "deps가 바뀌면 다시 실행", `<T>` ≈ `list[T]`, `as` ≈ `typing.cast`, `??` vs `or`), `BulkConfirmModal.tsx`(83줄) **한 컴포넌트 정독**(미션: 버튼 문구 하나 바꾸고 `npx tsc --noEmit` 통과)을 넣습니다. 그리고 **UI 선택지를 명시**합니다: "① 09강 353줄 바닐라(권장, 09-09 원칙) ② DayPilot React(팀에 프론트 경험자가 있을 때)". 12-12 2h는 그대로 두고 Node 설치를 사전 과제로 돌립니다.
6. **예상: 09-07 Δ +3.0 → +1.5, 12-12 실질 Δ +4.0 → +2.0(8.5 → 7.0).**

---

### 🟥 S8. `06-02 → 06-03` · `06-04 → 06-05` — 평가기 순서 역전 + 과정 최대 정규식 절벽 + 평가 누수 시범

**① 정확한 위치**
- `notebooks/unit-06/03_failure_trace_a_vs_b_diagnosis.ipynb nb c1 L15`("05강에서 직접 구현할 … 미리 불러와"; HTML `03-*.html:40`도 같음). **`nb c5`(230줄)**: L62 고장 주입 분기(`generation_misread` 프롬프트: "첫 번째 문단만 읽고 … 뒤쪽 문단은 읽지 마세요"), **L81 `fixed` 프롬프트에 문항별 정답 쪽수·키워드 하드코딩**("보냉백 … 1쪽 요약표 … '1년'(2쪽) … 1,2쪽/2,3쪽을 표기"), L104-153 진단기(8파라미터), L157-205 `run_diagnosis_case`(9파라미터). 바로 아래 `HTML :586-589`은 "P100 하드코딩 금지"라고 경고합니다. `nb c11` 100줄.
- `notebooks/unit-06/05_rule_based_evaluators.ipynb nb c3`(111줄): L17-27 `_CANONICAL_ABSTAIN_SENTENCE_RE`(중첩 `(?:…)`, 조사 선택 `(?:을|를|이|가|은|는)?`), L41-70 **`compiled.match(text, pos)` + `m.end()` 수동 스캐너**. `nb c7`(140줄): 7키 오류 dict 리터럴 5회 반복 + `citation_accuracy`의 조기 반환 규칙 7개. `05-rule-based-evaluators.html`은 Cell 6/10/12/14/16만 수록해서 **c3·c7은 웹 교재에 없습니다.** `KEYWORD_SYNONYMS["20,000원"]`은 **holdout Q09 전용 값**입니다(누수).

**② 점프와 막힘 현상**: `06-02 6.5 → 06-03 8.0 (+1.5)`, `06-04 5.5 → 06-05 8.5 (+3.0)`. 06-03에서는 4요소 인용 계약을 **아직 모르는** 학습자가 그 결과로 원인을 분류합니다. 고장 주입을 밝히지 않으니 "LLM은 원래 이렇게 오독한다"로 일반화하고, `fixed`가 성공하는 이유가 **평가셋에 맞춘 프롬프트**라서 "하드코딩 금지"와 정면으로 모순됩니다. 정규식 학습 경로는 Unit 01 `\d+` → 04 lookaround → **곧바로 한국어 문장 문법을 기술하는 9줄 정규식**으로 수직 상승합니다.

**③ 완화 처방**
1. **[순서 교정] 06-03 앞에 "4요소 인용 계약 1쪽 요약"을 미니 섹션으로**: `validate_citations`의 입출력 예 3개만 보여 주고, 내부 코드는 05강에서 다룹니다. 또는 06-05의 핵심을 06-03 앞으로 옮깁니다.
2. **[06-03 c5 230줄 → 5셀]** [5-1] `PROMPTS = {"injected_misread": "... # ⚠️ 실습용 고장 주입: 일부러 앞 문단만 읽게 만든 취약 프롬프트", "retrieval_miss": ..., "fixed": "원칙 조항과 다음 쪽 예외 조항이 함께 있으면 둘 다 서술하고, 실제 사용한 모든 문단의 쪽수를 표기하라"}` (**문항별 쪽수·키워드 제거**) [5-2] `retrieve_chunks`(30) [5-3] `generate_answer`(15) [5-4] 진단 순수 함수 + LLM 없는 단위 테스트 3개(50) [5-5] `run_diagnosis_case(spec, mode, tag)`(30, 9인자 → `spec` 1개). B200_SPEC 교차 검증(c13)은 **본 실험**으로 올려 일반화를 증명합니다.
3. **[06-05 c3 111줄 → 개념 우선 3단 노출]**
   ```python
   # [셀 3-1] 정규식 없는 화이트리스트 — 아이디어를 5분 만에 (15줄)
   ALLOWED = ["제공된 문서에서 확인할 수 없어 답변을 보류합니다.",
              "자세한 사항은 고객행복센터로 문의해 주세요."]
   def is_pure_abstain(answer: str) -> bool:
       rest = answer
       for s in ALLOWED:
           rest = rest.replace(s, "")          # 허용 문장을 다 벗겨 내고
       return rest.strip() == ""               # 남은 게 0글자여야 통과
   for a in [ALLOWED[0], ALLOWED[0] + " 다만 4,900원입니다.", ""]:
       print(is_pure_abstain(a), "|", a[:30])
   ```
   [3-2] "어미·조사 변형까지 허용하려면?" → 미니 문법 3개 `(?:A|B)`, `X?`, `\s*` + `re.fullmatch(r"답변을?\s*보류(?:합니다|하겠습니다)\.?", s)` 4개 입력 테스트(15줄) → [3-3] 실전 엔진은 `from langchain_lecture.eval_utils import validate_canonical_abstention`으로 가져오고, 9줄 정규식 원문과 줄별 "허용 표현 예시" 표는 **심화 펼침**으로 둡니다.
4. **[06-05 c7 140줄]** `citation_accuracy`의 규칙 7개를 md 표(규칙 → 반례 → 점수)로 먼저 보여 줍니다. `_bad(raw, err, **partial)` 헬퍼로 5회 반복을 없애면 140줄 → ~95줄이 되고, 이를 3셀로 나눕니다. 웹에는 접이식(`<details>`) 전체 코드와 핵심 20줄 발췌를 수록합니다.
5. **[누수 제거]** `KEYWORD_SYNONYMS`는 dev와 합성 픽스처에서 근거가 확인된 항목만 남기고 출처를 주석으로 적습니다(`"20,000원"`, `"밀봉"` 재검토).
6. 시수 변화 없음. **예상: 06-03 8.0 → 6.5, 06-05 8.5 → 6.3.**

---

### 🟧 A1. `05-06 → 05-07` — 체크포인터 + 아직 배우지 않은 도구 호출 + 타임 트래블 (Δ +3.0)

**① 위치**: `notebooks/unit-05/07_checkpointer_and_threads.ipynb nb c11`(85줄: L4 `ToolNode, tools_condition`, L10-25 `@tool` 2개, L29 `bind_tools`, L41 `add_conditional_edges("chatbot", tools_condition)`, L46-49 `compile(checkpointer=..., interrupt_before=["tools"])`, L71 `tool_calls`, L75 `stream(None, config)`), `nb c13`(30줄: `get_state_history`, `next(s for s in ... if ...)`), `nb c10` md("자세한 원리는 Unit 08-01" 전방 참조), `nb c15`(`APPROVE_DEPOSIT_TOOL=False`면 스레드가 멈춘 채 방치되고 거절 경로가 없음). `tools_condition`은 `web/pre-mid/unit-05/04-conditional-edges.html:186-190`의 "경로표를 꼭 적어라"와 충돌합니다.

**② 점프와 막힘**: `05-06 4.5 → 05-07 7.5 (Δ +3.0)`, 신규 개념 13개. 대주제가 3개(영속·스레드 격리 / 정적 HITL / 타임 트래블)인데 Unit 08의 도구 호출 과정까지 겹칩니다. 거절이 없으니 "승인만 있는 HITL"이라는 멘탈 모델이 굳습니다.

**③ 처방**
1. **[워밍업 미니 셀 · c10 앞] 도구 없는 HITL 20줄**: 중단과 재개 메커니즘만 먼저 체득합니다.
   ```python
   builder = StateGraph(NoticeState)
   builder.add_node("draft_notice", draft_notice); builder.add_node("send_notice", send_notice)
   builder.add_edge(START, "draft_notice"); builder.add_edge("draft_notice", "send_notice"); builder.add_edge("send_notice", END)
   app = builder.compile(checkpointer=InMemorySaver(), interrupt_before=["send_notice"])
   cfg = {"configurable": {"thread_id": "hitl-warmup"}}
   app.invoke({"draft": ""}, cfg)
   print(app.get_state(cfg).next)   # ('send_notice',) ← 발송 직전에 멈춤
   app.invoke(None, cfg)            # 사람이 승인 → None으로 재개
   ```
2. **[코드 투명화]** `tools_condition` 옆에 내부 동작을 5줄로 직접 구현한 라우터를 나란히 둡니다: `def route(state): return "tools" if state["messages"][-1].tool_calls else END`. 그리고 "도구 호출 3줄 요약" 콜아웃(Unit 08-01 예고)을 붙입니다.
3. **[거절 경로 셀 12줄]** `graph.update_state(cfg, {"messages": [ToolMessage(content="사용자가 결제를 거절했습니다", tool_call_id=...)]}, as_node="tools")` 후 재개합니다(08-13 Tier 2로 가는 다리).
4. **[셀 분할]** c11 → 도구 정의(25) / 그래프+중단(25) / 재개(15). 타임 트래블의 `next(genexpr)`에는 "조건에 맞는 첫 원소를 꺼내는 관용구" 주석을 답니다. 일정이 허락하면 05-07a(체크포인터·스레드)와 05-07b(정적 중단·타임 트래블)로 2분할합니다. **예상: 7.5 → 6.0.**

---

### 🟧 A2. `10B-03 → 11-01` — 단원 경계의 개념 계열 전환: 덕타이핑 클라이언트 + 숨김 헬퍼 + OTel SDK

**① 위치**: `web/post-mid/unit-11/01-service-end-to-end-trace-and-version-manifest.html:92`(100줄, `nb c2`: `InMemoryTraceCollector`를 `client=`에 **덕타이핑으로 주입**, 프로토콜 미설명), `:203`(63줄, `nb c4`), `:305`(**114줄**, `nb c8`), `:558`(63줄, `nb c14`: `TracerProvider`/`SimpleSpanProcessor`/`InMemorySpanExporter`/`Client(tracing_mode="otel")`/`configure_trace_policy`), **숨김 `nb c6` 93줄**(`fetch_order_from_db`·`retrieve_policy_chunks`·`generate_care_answer`: HTML CODE#3이 호출하지만 정의는 HTML에 0회)

**② 점프와 막힘**: 정규화 Δ는 `10B-03 8.5 → 11-01 8.5 = 0`으로 **고원이 유지**되고, 인덱스(11-00 4.5) 대비로는 +4.0입니다. Deep Agents(하네스)에서 관측성·OTel로 **개념 계열이 통째로 바뀝니다.** 단일 Trace 아래 `['llm','retriever','tool']` 자식이 **왜** 생기는지 추론할 수 없습니다(정의를 볼 수 없기 때문). `configure_trace_policy`가 전역 상태를 바꿔서 `finally`에서 원복한다는 핵심도 주석 1줄뿐입니다.

**③ 처방**
1. **[숨김 제로]** `nb c6`을 HTML로 승격합니다(함수 3개 각 25~30줄, `@traceable(run_type="tool"|"retriever"|"llm")` 하이라이트).
2. **[개념 브리지 · 덕타이핑 박스 10줄]**
   ```python
   class PrintingClient:          # LangSmith Client 흉내 — 메서드 이름만 맞으면 OK (덕 타이핑)
       def create_run(self, **kw): print("create_run →", kw.get("name"), kw.get("run_type"))
       def update_run(self, run_id, **kw): print("update_run →", run_id, sorted(kw))
   with tracing_context(enabled=True, client=PrintingClient()):
       lookup_order("ORD-2026-1001")      # @traceable 함수 1개
   ```
   "10B-03에서 가짜 모델을 끼워 넣었듯, 오늘은 가짜 **수집기**를 끼워 넣습니다"라는 연결 문장을 붙입니다.
3. **[다이어그램] OTel 3단 그림**: Span 생성(Provider) → Processor(즉시/배치) → Exporter(메모리/OTLP). "망분리 금융사에서는 Exporter만 사내 Collector로 바꾼다" 1문장과 13줄 브리지 예제(§3 Unit 11 원문, 부록 D App B #5)를 둡니다.
4. **[셀 분할]** c2 100줄 → 재귀 마스킹 / 수집기 클래스 / 스키마·색인 준비 3셀. c8 114줄 → 반례 / 엔드포인트 정의 / 실행 3셀. c14 63줄 → OTel 3단 / 정책·실행 / 속성 검증. **예상: 인덱스 대비 +4.0 → +2.5.**

---

### 🟧 A3. `09-02 → 09-03 → 09-04` — Hello World 없는 FastAPI, SSE를 만드는 코드가 없는 "SSE 강의"

**① 위치**: `web/post-mid/unit-09/03-fastapi-async-lifespan-and-pydantic-contracts.html:94`(31줄, `nb c3`: `traced_lifespan` + `ASGITransport` + `asyncio.gather`를 한꺼번에), `nb c1`(34줄, HTML 미노출: `importlib.util.spec_from_file_location` 동적 로더, 6개 노트북에 복붙). `04-sse-streaming-and-hitl-resume-endpoints.html:307`(**107줄**, `nb c7`: edit 400 / 동시 2회 `[200,409]` / notice edit / reject를 한 셀에), `L240`(57줄), `L167`(54줄), `L432`(54줄). 09-04 HTML에서 `yield`·`event_generator`·`StreamingResponse`는 **0회**입니다. 실제 생산자는 `apps/unit-09/care_agent_api.py:1207-1306`(중첩 비동기 제너레이터, 6단), `:1309-1413`(`asyncio.Lock` → `pg_try_advisory_lock(hashtext(%s))`), `:859`(`FOR UPDATE`)에 있습니다.

**② 점프와 막힘**: `09-02 6.0 → 09-03 7.5 (+1.5) → 09-04 8.5 (+1.0)`. 전반부·U07·U08 HTML 전체에서 `@app.`·`uvicorn`·HTTP `422`는 0회입니다. 라우트가 HTTP 요청에 매핑된다는 모델조차 없는데 앱 수명주기와 인메모리 HTTP 클라이언트를 함께 배웁니다. SSE **생산자**는 3강 뒤 "프론트엔드 강의"인 09-07 `L244`에서 처음 나와서 **순서가 거꾸로**입니다.

**③ 처방**
1. **[워밍업 · 09-03 맨 앞 40분] FastAPI 0→1** (터미널에서 `uv run uvicorn step0_hello:app --reload` → `/docs`)
   ```python
   from fastapi import FastAPI
   from pydantic import BaseModel, Field
   app = FastAPI()
   class Ask(BaseModel):
       message: str = Field(min_length=1, max_length=20)
   @app.get("/health")
   def health(): return {"ok": True}
   @app.post("/ask/{thread_id}")
   def ask(thread_id: str, body: Ask): return {"thread": thread_id, "echo": body.message}
   ```
   Swagger에서 빈 문자열을 보내 **422를 눈으로 확인**한 다음에야 `ASGITransport`를 "같은 요청을 포트 없이 보내는 테스트용 방법"으로 소개합니다. 09-03 CODE#1은 3셀(lifespan만 / 라우트 1개 + 단건 요청 / `gather` 5건)로 나눕니다.
2. **[워밍업 · 09-04 1절] SSE 생산자 12줄** (09-07 `mini_sse_app`의 핵심을 앞당김)
   ```python
   @app.post("/demo/stream")
   async def demo_stream():
       async def gen():
           for word in ["환불", "규정", "안내"]:
               yield f"data: {json.dumps({'type': 'token', 'text': word}, ensure_ascii=False)}\n\n"
           yield 'data: {"type": "done"}\n\n'
       return StreamingResponse(gen(), media_type="text/event-stream")
   ```
   그다음 `care_agent_api.py:1255-1306` `event_generator`를 **"위 12줄 + astream 루프 + 마스킹"**으로 주석을 달아 보여 줍니다.
3. **[셀 분할]** 107줄 → 시나리오별 4셀 + 공용 `post_resume()` 헬퍼. **"3중 락 분해 실험"** 셀을 새로 만들어, `app.state.thread_locks`를 끄고도 advisory lock이 409를 내는지, 둘 다 끄면 `FOR UPDATE`만으로 티켓이 1건으로 유지되는지 단계별로 관찰합니다. `stream_mode` 튜플은 `print(mode, type(chunk))` 5줄로 먼저 봅니다.
4. **[읽기 지도]** 09-04 서두에 `care_agent_api.py` 1,413줄 **"읽기 지도" 표**(정독: L635-646 계약, L648-691 소유권, L1126-1157 lifespan, L1207-1306 stream, L1309-1413 resume / 건너뛰기: L286-634 결정론 모델)를 고정하고, `care_agent_api_lite.py`(약 250줄)를 함께 제공합니다. `load_care_api` 6회 복붙은 `load_course_app("unit-09")` 헬퍼로 바꿉니다. **예상: 09-04 8.5 → 7.5.**

---

### 🟧 A4. `04-05 → 04-06` (+ `04-09 → 04-10`) — 비동기 첫날 오후의 2단 점프, 개명 재작성 벽

**① 위치**: `notebooks/unit-04/05_python_async_for_llm.ipynb` 전체(개념 10개, `nb c15` Semaphore(4)에 작업 4개라 제한 효과가 안 보임). `notebooks/unit-04/06_parallelization_and_partial_retry.ipynb nb c3`(93줄, 워커 3개 복제, 웹 미수록), **`nb c9`(114줄)**: L27-37 중첩 `async def tracked_*` **클로저**(과정 A 미학습), L39-43 코루틴을 dict에 **미리 생성**, L47 `gather(*tasks.values(), return_exceptions=True)`, L54 `isinstance(res, Exception)`, L65 백오프(attempt=0 고정이라 2배씩 커지는 현상이 안 보임), L69-73 `lambda` 재실행 팩토리. **`nb c11`(112줄)**: L4 `dict[str,str] | list[str] | tuple[str, ...]`, 실제 LLM 6회 호출. `notebooks/unit-04/10_stopping_conditions_and_guardrails.ipynb nb c3`(**191줄**: 09강 코드를 **개명 재작성**, `EvaluationResult→EvalVerdict`, `missing_items→failed_rules`, **L97 `score=min(verdict.score, 60)`**이 정체 감지를 "보장"하는 인공물)

**② 점프와 막힘**: `04-05 6.0 → 04-06 7.5 (+1.5)`, **같은 27일차 오후**입니다. 이어서 `04-09 5.0 → 04-10 6.5 (+1.5)`. Unit 04는 하루 2강 구조라 **오후 강의가 늘 절벽**입니다(오전→오후 +1.5, +1.0, +1.5, +2.0, +1.5).

**③ 처방**
1. **[일정 · 시수 불변 swap]** 04-05를 26일차 오후로 당기거나 04-06을 28일차 오전으로 미뤄 **비동기 기초와 실전 사이에 하룻밤**을 둡니다.
2. **[04-05 보강 2셀]** (a) Semaphore 시각화: `asyncio.sleep` 가짜 작업 8개 × `Semaphore(2)`로 `[t=0.0] 1,2 시작 → [t=1.0] 3,4 시작…` 로그 출력(15줄, 비용 0) (b) "gather 중 하나가 터지면?" 예고 셀(8줄)
3. **[워밍업 미니 셀 · 04-06 c9 앞] 클로저 다리 12줄** (06-08 c2의 설명을 이곳으로 앞당김)
   ```python
   def make_counter():
       n = 0
       def inc():
           nonlocal n          # 바깥 함수의 n을 '고쳐 쓰겠다'는 선언
           n += 1
           return n
       return inc
   c = make_counter(); print(c(), c(), c())   # 1 2 3 — 안쪽 함수가 바깥 변수를 '기억'(= 클로저)
   ```
4. **[셀 분할]** c9 → [9-1] `for a in range(4): print(a, compute_backoff_delay(a))`로 0.15→0.3→0.6→1.2 관찰(10) [9-2] `make_tracked(name, fn)` 팩토리 1개로 1차 병렬과 분류(35) [9-3] 실패분만 재시도 + 호출 횟수 확인(40, `lambda n=n:` 기본 인자 바인딩 시연). c3 → `REVIEW_SPECS` + 단일 `review()` + `with_fault()` 래퍼. c11 → 집계기 / 출력 / 오프라인 테스트 / 실호출(선택), 유니온 인자는 `dict[str,str]` 하나로 통일합니다.
5. **[04-10 c3 191줄]** 09강 이름(`EvaluationResult`, `generate_draft`, `evaluate_draft`)을 그대로 import하고, `with_usage` 계측 래퍼 → 골격(`PASS`/`MAX_ITERS`) → `+NO_IMPROVEMENT` diff → `+토큰 예산` diff 순으로 **조건을 하나씩** 추가합니다. `validate_constraints`는 0번 셀로 옮기고, "클램프와 정체 감지의 관계" 주의 박스를 둡니다.
6. **[오후 워밍업 고정]** Unit 04 오후 강의 첫 15분은 "오전 핵심 함수 호출 1~2회 + 예측 퀴즈" 셀로 고정합니다. **예상: 04-06 7.5 → 6.3, 04-10 6.5 → 5.5.**

---

### 🟧 A5. `03-13 → 03-13b → 13c → 14 → 14b` — 8.0 고원 5강과 시수 역배분

**① 위치**: `notebooks/unit-03/13b_hybrid_search_bm25_and_rrf.ipynb 셀4`(`nb c3`, `L127-173`, 47줄, `TOKEN_PATTERN` `L132`: 알터네이션 4개 + 비캡처 + `{3}` + `[가-힣]`), `셀8`(37줄, RRF), `셀10`(`nb c9`, 81줄: 평가셋 ~55줄 + 지표 함수 재정의). `13c_contextual_retrieval_chunk_enrichment.ipynb 셀2`(`nb c1`, 69줄), `셀6`(54줄, 청크마다 `client.responses.parse` 수십 회), `셀12`(`nb c11`, 89줄). `14_reranking_with_flashrank.ipynb 셀4`(`nb c3`, 61줄, 지표 함수 **세 번째 복붙**), `셀10`(55줄, `rrf_k=10, weights=[1.5,1.0]` 매직 넘버). `14b_multimodal_vision_pdf_table_chart_rag.ipynb 셀6`(`nb c5`, 80줄), `셀8`(`nb c7`, 84줄). 웹 헤더에 13c·14b는 **"2시간"**.

**② 점프와 막힘**: `03-13 6.5 → 13b 8.0 (+1.5) → 13c 8.0 → 14 8.0 → 14b 7.5 → 15 8.5`. **≥7.5가 5강 연속**입니다. 시간당 코드는 13c 153줄/h, 14b 165줄/h인데 03-12는 21줄/h로 **7~8배 역배분**입니다. 13b의 `SimpleBM25Retriever.search_with_score`가 13c·14에서 `.search(..., allowed_ids=)`로 **조용히 바뀝니다.**

**③ 처방**
1. **[워밍업 미니 셀 · 13b 셀4 앞] BM25 손계산 6줄**
   ```python
   from collections import Counter; import math
   docs = ["반품 14일 반품", "보냉백 회수", "반품 7일"]
   tf = [Counter(d.split()) for d in docs]
   print(tf[0]["반품"])                                     # TF: 문서 0에 '반품'이 2번
   df = sum("반품" in t for t in tf); print(df)              # DF: 3개 중 2개 문서에 등장
   print(math.log(1 + (3 - df + 0.5) / (df + 0.5)))          # 흔한 단어일수록 IDF가 작다
   ```
   이어서 토크나이저를 "입력 → 출력 표"(`"제4조의2 시행"` → `['제4조의2','시행']` 등 6행)로 먼저 공개하고 정규식은 접힘으로 둡니다. RRF는 `1/(60+r)` 손계산 표로 보여 줍니다.
2. **[공용 모듈 · Wave 0] `langchain_lecture.retrieval_metrics`** + 골든셋 JSON(`must_have` 문자열 저장, chunk_id는 실행할 때 탐색)을 만듭니다. 그러면 13b 셀10은 81줄 → ~10줄, 13c 셀12는 89줄 → 25줄, 14 셀4는 61줄 → 25줄이 됩니다. 13c 셀8 위에는 API가 바뀌었다는 고지 2줄을 둡니다.
3. **[비용 가드]** 13c 셀6에 `DEMO_LIMIT = 3` 스위치를 두고, 결과는 `data/cache/contextual_prefix_u03_13c.json`에 저장해 재사용합니다. SDK로 돌아가는 이유도 1줄로 밝힙니다.
4. **[심화 격하]** 14의 2단 재융합은 "실험 노트" 심화 박스로 내리고, `rrf_k ∈ {10,30,60}` × `weights ∈ {1:1, 1.5:1, 2:1}` Hit@3 ablation 표를 미리 보여 줍니다. 14b는 바이트 워밍업 3줄(`"카".encode()` → `b64encode` → 역변환) 다음 셀6을 5셀로, 셀8을 3셀로 나눕니다.
5. **합계 0 재배분(Unit 03 총시수 유지)**: 03-12 12→8h(−4), 03-11 8→6h(−2) → 13c +2h, 14b +2h, 03-03/04를 15일차로 분리(+2h). **예상: 고원 8.0 → 6.5~7.0.**

---

### 🟧 A6. Unit 12 시점 브리지 — 43일차(Part 1)의 선수지식 역전과 86일차(Part 2)의 무장치 재진입

**① 위치 (§1-5에서 직접 확인)**
- **43일차**: `web/pre-mid/unit-06/10-regression-registration-and-midterm-bridge.html §4`(L268~)에는 중간 프로젝트 체크리스트가 있지만 **Unit 12 링크가 0개**입니다(브리지는 `web/pre-mid/reading-guide.html:183-190`에만 있음). `web/post-mid/unit-12/index.html:47`의 🌱 가드는 좋지만, 같은 페이지가 DayPilot 트리(Docker PG16 + FastAPI 5계층 + React/Vite/TS/Tailwind)를 첫 화면에 보여 줍니다. **`12-01`은 🌱가 0개**이고 `L133-143` 안티패턴 예시가 `@app.post` + `sqlite3` + `eval` + f-string SQL입니다(43일차엔 FastAPI·SQL 모두 미학습). `12-02:253` 자가진단 5문항 중 3문항(npm 허용목록, `goal_id` 403 테스트, Pydantic↔TS Enum)은 Streamlit+Chroma 팀에 적용할 수 없습니다. `12-03:138` 템플릿은 `uv run pytest -q`를 **필수 검증 명령**으로 요구합니다(전반부 pytest 0회). `12-04`의 EARS 5유형 예시 5행은 **전부 REST/SSE**(`POST /api/goals/decompose`, `201`, `401/403/409`)이고, `:177` 템플릿은 `tests/test_rag_abstain.py`를 요구합니다.
- **86일차**: `web/post-mid/unit-11/08-*.html`과 `unit-11/index.html`에 **Unit 12 링크 0개**. `12-05`에는 Part 1(01~04) 링크가 0개이고 복습 장치가 없으며, `:206`에 웹 교재 최초의 `@pytest.fixture(autouse=True)` + `yield`, `:277`(67줄)에 `StrEnum`·`ZoneInfo`가 처음 나옵니다.

**② 점프와 막힘**: 43일차는 `06-10 7.5 → 12-01 4.5`로 **수치상 −3.0**입니다. 그러나 EARS 문법을 배우러 온 학습자가 `409 Conflict`·SSE·`pytest` 어휘부터 해독해야 하므로 **예시를 이해하지 못하면 변환 연습이 불가능**합니다. 86일차는 `11-08 7.5 → 12-05 6.5 (−1.0)`이지만 43일 동안 쓰지 않은 Glossary·SSOT·EARS를 다시 꺼내야 합니다.

**③ 처방** (세부 명세는 §4-C)
1. `12-01` 상단에 **🌱 가드 표준 문안**(부록 D App A의 HTML 그대로)과 12-01 전용 3줄("`@app.post`는 Unit 09 문법 — 오늘은 `eval`·전역 DELETE·f-string SQL 세 가지 위험만 찾으세요")을 넣습니다.
2. EARS 표·10대 실패 사례·AGENTS.md 정본에 **[43일차 RAG 예시] / [86일차 DayPilot 예시] 탭**을 둡니다(기존 3탭 UI 재사용). 예: *WHEN 사용자가 2025년 구매 주문번호로 반품 기한을 물으면, THE SYSTEM SHALL v1.0 청크만 검색해 "7일"과 `[출처: 문서명, v1.0, 1쪽]`을 반환한다.*
3. 43일차 템플릿의 검증 명령은 `uv run python scripts/smoke_rag.py`(assert 3줄)로 바꾸고 "pytest는 Unit 10/12에서" 각주를 답니다. 또는 12-03에 **pytest 15분 미니 블록**을 둡니다.
4. `06-10 §4`에 "▶ 43일차 첫날 필수: Unit 12 Part 1(00~04강)" 링크 카드를 두고, `11-08` 끝에 "▶ 86일차: Unit 12 Part 2(05~12강)" 카드를 둡니다. `12-05` 서두에는 **Part 1 30초 복습 카드**(AGENTS.md 4섹션·EARS 5유형·3-Strike Rollback 각 1줄)와 "fixture의 `yield` = 09-03 `lifespan`과 같은 모양" 연결 박스를 넣습니다.

---

### 🟧 A7. `01-10 → 01-11 → (과정 A) 02-07` — 신규 개념 20개 과적재와 "12~13강 생략 가능" 약속 위반

**① 위치**: `notebooks/unit-01/11_modules_typing_async_intro.ipynb 셀6`(`nb c5`, `L141-171`: `importlib.util.spec_from_file_location` → `module_from_spec` → `exec_module`, **웹 교재 미수록**), `셀14`(`nb c13`, `L408-451`, 44줄: 데코레이터(클로저)·상속·lambda·`:=`·`re`를 한 셀에). `10_classes_and_instance_state.ipynb 셀12`(상속·`super()`를 11강 브리지보다 먼저 사용). 약속 문구: `web/pre-mid/unit-01/index.html:99-101`, `web/pre-mid/reading-guide.html:31,40`, `11-modules-typing-async-intro.html:309-312`. **위반 지점**: `02-07 셀8`(`@field_validator` + `@classmethod` 2겹 적층, 웹 툴팁 1줄), `02-09 셀4`(`**{...}`), `02-08 셀14`·`03-04 셀4/6/8`(`time.perf_counter`), `03-13c 셀6`(`{**m, ...}`), `02-05 셀4`(`getattr` 기본값). 파일명에는 `async_intro`가 있는데 async 내용은 0줄입니다(→ S5로 전이).

**② 점프와 막힘**: `01-10 5.5 → 01-11 6.5 (+1.0)`인데 신규 개념이 **20개**로 01~08 평균(11개)의 1.8배입니다. 과정 A 학습자는 공식 안내를 믿고 12~13강을 건너뛰었다가 02-07에서 데코레이터 적층과 `@classmethod`를 처음 봅니다.

**③ 처방**
1. **[분할] 01-11 → 11a 모듈·환경변수 / 11b 타입 힌트·읽기 브리지**: 시수를 고정해야 하면 2h+2h로 나누고, `importlib`를 걷어 내 생긴 시간을 브리지에 씁니다.
2. **[코드 단순화] 동적 임포트를 "진짜 파일 + 평범한 import"로**
   ```python
   from pathlib import Path
   Path("my_receipt_utils.py").write_text(
       'def format_menu_line(menu, krw):\n    return f"[{menu} | {krw:,}원]"\n', encoding="utf-8")
   import my_receipt_utils                    # 01강부터 써 온 바로 그 import 문
   print(my_receipt_utils.format_menu_line("아이스 바닐라라떼", 5000))
   ```
   `importlib`는 "숫자로 시작하는 파일명 임포트" 심화 박스로 내리고 03-16·04-11·05-13·09-03에서 다시 소개합니다.
3. **[워밍업 미니 셀] 데코레이터 3단계**: ① 함수도 값(`say = greet`) ② 함수를 받아 앞뒤를 덧붙인 새 함수를 돌려줌 ③ `@with_log` = `greet = with_log(greet)`의 줄임. 그다음 `*args, **kwargs` 원본을 보여 줍니다.
4. **[약속 지키기] 11b 브리지에 3~5줄 셀 5종 추가**: `@classmethod`("인스턴스 없이 클래스 이름으로 부르는 메서드, `cls`를 받음"), 데코레이터 적층("아래쪽이 먼저 감싸고 위쪽이 다시 감쌈", 양파 그림), `**dict` 언패킹(`{**base, "b": 2}`), `time.perf_counter()`("스톱워치 두 번 찍어 빼기"), `getattr(obj, name, default)`. 지키지 못한다면 안내 문구를 "02-07·02-09·03-04·03-13c 진입 전에 01-12 셀10과 01-13 셀6만은 꼭 보세요"로 고칩니다.
5. 10강 셀12(상속)는 11강 브리지 뒤로 옮기거나 셀11 앞에 "상속 3줄 미리보기" 박스를 둡니다. async 6줄 맛보기를 넣거나 파일명을 정정합니다.

---

### 차순위 주요 절벽 (16~25위 · P1/P2 작업 패키지에 포함)

| 순위 | 위치 | 점프 / 증상 | 핵심 처방 | 근거 |
|---|---|---|---|---|
| 16 | **06-07 c7 (274줄)** + 06-09/06-10 | Δ +2.0. "Unit 05 CRAG"라는 이름의 다른 그래프(5노드·k=4), 게이트 알고리즘(`eval_utils.py:1711-1805`) 은닉, `"2026" in q → v2.0`(05-09 `AMBIGUOUS`와 모순), **REG01 해답이 06-09 프롬프트에 미리 들어 있음** | `crag_lab.build_crag_graph(variant="eval_v2")` + 변경점 표, 30~40줄 `mini_gate` 직접 구현 후 `eval_utils`와 일치 확인, `resolve_target_version` 재사용, REG01 "발견→수리→회귀" 서사 복원 | 샤드 2 C-17·C-18 |
| 17 | **08-13 ~ 08-16 거버넌스 4연타** | 7.5~8.0 고원, 125·119·114·**188**줄 셀, 08-14/15는 4h에 81·88줄/h, 연출 미공개(08-15 첫 시도 하드코딩·평가자 프롬프트에 정답 수치), `SESSION_GUARD` 전역 dict(08-08 경고와 모순) | `decide()` 헬퍼·셀 분할, 08-16 `CASES` 데이터 기반(188→~60줄), 연출 공개·정답 수치 제거, 정상 송금 경로 시연 | 샤드 3 §4-11 |
| 18 | **10B-02 / 10B-03** | 2h에 129·102줄, 시간당 ~190줄, 코드 속 문자열 속 코드(3중 층위), 실제 LLM 하드 assert | 소스·테스트를 실제 파일로, L393 셀 주제별 4셀, 10B-03 3h(10B-01 2.5h로 축소, 합계 0), soft_check | 샤드 4 §3.9 |
| 19 | **03-07 c9 (62줄)** | Δ +2.0. 구분자 우선순위 × `page_joiner` 상호작용을 표 결과만 보고 역추론, 하드코딩 단언 | 20자 장난감 워밍업 + 4셀 + 탐색형 단언 | 샤드 1 C12 |
| 20 | **05-08 → 05-09** | Δ +2.0. ISO 날짜 문자열 사전순 비교 트릭, `AMBIGUOUS` 3상태, 9필드 State | 진리표 워밍업(`"2026" < "2026-09"` 함정), `build_chroma_filter` 독립 셀, 6건 assert → 일치율 | 샤드 2 C-10 |
| 21 | **04-07 → 04-08** | Δ +2.0. 같은 이름 `plan_subtasks`가 동기 → 비동기·3튜플로 바뀜, `clamp_plan` 미재사용 | 07강 끝 "동기→비동기 변환 diff" 셀, `clamp_plan` 재사용, 단계별 출처 라벨 다이어그램 | 샤드 2 C-04 |
| 22 | **08-07 → 08-08** | Δ +1.5. 신원 주입 API 3종 혼재, 5절 84줄에 `@dataclass(frozen)`·`ToolRuntime[T]`·시맨틱 Store | **신원 주입 판정표**(정본 = `context_schema`+`ToolRuntime`), 5절 2분할, 단언을 에이전트 응답 기준으로 | 샤드 3 §4-8 |
| 23 | **11-07 → 11-08** | Δ +2.5. 103줄 `run_v2_repaired_service`가 11-02 로직을 거의 복제, `cite=1.0` 채점 불투명, "멀티스테이지" 오기 | `rag_service.answer_with_citations()` 공용화 + diff 블록만, 채점 규칙 1문단, L581 정정 | 샤드 4 §3.13 |
| 24 | **12-10 → 12-11** | Δ +2.0. U09에 없던 FastAPI 관용구(`exception_handler`·`CORSMiddleware`·`Annotated[...,Depends()]`), `{{}}` + `sql.SQL.format` | "U09 ↔ DayPilot 관용구 대응표", `{{}}` 2단계 그림 | 샤드 4 §3.17 |
| 25 | **10-07 (8h)** · **10-02/03/08** | pytest 강의에 `def test_` 0줄, Dockerfile·compose·workflow YAML 원문 미노출(시뮬레이션 세금) | pytest 3단계 다리 + `conftest.py` 전문, 설정 원문 정독 → 실제 1회 실행 → 시뮬레이터는 심화로 | 샤드 4 §3.5·§3.8 |
| (기타) | 02-06~09 범위 폭주, 02-10~13 Streamlit 노트북 혼선, 06-01 숨은 로컬 폴백 몽키패치, 08-09 검증하지 않는 Bearer 토큰(보안 오개념), 08-06 압축 3종 한 셀, 10-06 EC2 절차 부재·개인 경로 하드코딩, 12-09 훅 스키마 3종 | | §3 각 단원 원문 해부 | 샤드 1~4 |

---

## 3. 단원별 전수 난이도 표 & 처방 레퍼런스 (`Unit 01` ~ `Unit 12`)

> **구성**: 단원마다 ① 요약 통계 ② **강의별 전수 표**(4개 샤드의 표 열을 그대로 옮기고 이 문서의 `정규화 Δ`와 `판정` 열을 추가) ③ 곡선 형태 ④ **절벽 해부(샤드 원문 보존)** 순서입니다. 원문 블록은 각 샤드의 `위치 → 막히는 이유 → 처방` 서술을 한 글자도 고치지 않고 옮겼습니다(제목 수준만 2단계 내림).
> **표의 `최대 셀 / 총 코드` 열**: U01~U08은 노트북 코드 셀 기준이고, U09~U12는 샤드 4가 쓴 **HTML `<pre>` 기준**입니다(노트북 숨김 셀은 괄호에 병기). 노트북 기준으로 다시 잰 값은 §4-B와 부록 E에 있습니다.
> **판정 범례**: **S** = 정규화 Δ ≥ +2.0 · **M** = +1.5 ~ <+2.0 · **Q** = 정성 절벽(사유 병기). 정규화 Δ 옆의 `(vs XX-YY)`는 단원 경계 비교 대상입니다.


### 3-1. Unit 01 · Python 기초와 Git (1일차~)

**요약**: 강의 15편 · 평균 **4.43** · 최고 7.5 (01-13) · S 0건  · M 0건 

#### 3-1-1. 강의별 전수 표

| 강의 ID | 제목 | 체감 난이도 | 샤드 Δ | 정규화 Δ | 판정 | 최대 셀 / 총 코드 | 신규 개념 | 핵심 병목 요약 |
|---|---|---|---|---|---|---|---|---|
| **01-00** | 단원 도입: 왜 Python 기초와 Git부터? | 1.5 | — | (인덱스) |  | 17 / 17 (웹) | 6 | 미리보기 코드 17줄에 미래 문법이 섞여 있음. 이동 카드가 01~08강만 있고 09~15강 카드가 없음(`unit-01/index.html:176`) |
| **01-01** | 변수와 기본 자료형·타입 변환 | 1.5 | — | — |  | 22 / 136 | 12 | 첫 셀부터 `from langchain_lecture import ...`(import는 11강). f-string·`.__name__` 선사용(주석으로 예고는 함) |
| **01-02** | 문자열 다루기와 f-string | 2.0 | +0.5 | +0.5 |  | 28 / 148 | 12 | 포맷 지정자(`:,` `:.6f` `:.1%`), `{{ }}` 이스케이프, `repr()` |
| **01-03** | 리스트와 튜플 | 2.5 | +0.5 | +0.5 |  | 25 / 142 | 13 | 셀14·16에서 dict·for·try·`hash()`·`isinstance()`·`enumerate`+중첩 언패킹 선사용 |
| **01-04** | 딕셔너리·집합·JSON | 3.0 | +0.5 | +0.5 |  | 33 / 151 | 13 | `.get("usage", {}).get(...)` 체이닝, `\|` 병합(3.9+), 직렬화·역직렬화 두 개념 동시 |
| **01-05** | 참조 공유 vs 얕은·깊은 복사 | 3.5 | +0.5 | +0.5 |  | 29 / 144 | 7 | 코드가 아니라 멘탈 모델(별칭·중첩 공유)이 병목. 그림·비유가 충분해 양호 |
| **01-06** | 조건문과 빈 값 점검 | 3.0 | −0.5 | −0.5 |  | 28 / 114 | 9 | Truthy/Falsy 표의 `f"{repr(val):12s}"` 포맷, 삼항식 |
| **01-07** | 반복문과 컴프리헨션 | 3.5 | +0.5 | +0.5 |  | 35 / 145 | 11 | `enumerate(zip(..., strict=True), start=1)`과 `(menu, price)` 중첩 언패킹을 한 줄에 |
| **01-08** | 함수와 가변 기본 인자 | 4.0 | +0.5 | +0.5 |  | 28 / 154 | 11 | 타입 힌트(`-> int`, `list[dict] \| None`)를 설명 없이 사용(정식 설명은 11강), `__defaults__` |
| **01-09** | 예외 처리와 파일 입출력 | 5.0 | +1.0 | +1.0 |  | 42 / 246 | 16 | 총 코드 +60%. 함수 객체를 리스트에 담는 고차 패턴(셀4), `with`·`tempfile`·`Path /`·`!r`·`err.lineno`·JSONL이 동시에 |
| **01-10** | 클래스와 인스턴스 상태 격리 | 5.5 | +0.5 | +0.5 |  | 41 / 184 | 13 | 상속·`super()`(셀12)를 11강 브리지보다 먼저 사용. `store or self.default_store` 관용구 미설명 |
| **01-11** | 모듈·환경변수·타입 힌트 + 읽기 브리지 | **6.5** | +1.0 | +1.0 | Q 인지 과부하(신규 20) | 44 / 208 | **20** | 한 강에 신규 개념 20개. 웹에 없는 `importlib` 동적 임포트(셀6), 브리지 셀14에 데코레이터(클로저)·상속·lambda·`:=`·re를 44줄로 압축 |
| **01-12** | [B] 코드 진단과 Strategy·Factory | 7.0 | +0.5 | +0.5 |  | 53 / 246 | 12 | `typing.Protocol` 구조적 타이핑, `@classmethod`, `lambda **kw` 레지스트리, lookbehind 정규식 `(?<=[.!?])` |
| **01-13** | [B] Adapter·Decorator·리팩터링 | 7.5 | +0.5 | +0.5 |  | **68** / 284 | 12 | 68줄 셀(셀4), 클로저+`nonlocal`+함수 속성(`wrapper.get_count`), 데코레이터 적층 순서 |
| **01-14** | Git 기초부터 브랜치·병합 | 5.5 | −2.0 (A경로 −1.0) | −2.0 |  | 34 / 123 | 15 | Git 개념과 `subprocess.run(["git", *args], ...)` 래퍼라는 이중 추상화. worktree는 제목에만 있고 실습은 없음(미리보기만) |
| **01-15** | GitHub PR·충돌·새 커널 재현 | 6.5 | +1.0 | +1.0 |  | 50 / 162 | 15 | bare 원격·클론 2개·충돌 마커·ipynb JSON·`nbconvert`·`sys.executable`을 50·49·40줄 셀 3개에. 충돌을 손으로 해결하지 않고 파일을 통째로 덮어씀 |

#### 3-1-2. 곡선 형태

과정 A(01~08) 평균 2.9, Δ ≤ +0.5인 **모범 구간**입니다. 09~11에서 계단식으로 오르고(+1.0/+0.5/+1.0), 12~13 과정 B는 7.0~7.5 고원, 14~15는 Git과 subprocess 이중 추상화입니다. 01-14의 Δ는 과정 B 직후 기준 −2.0, 과정 A 경로 기준 −1.0입니다. **핵심 위험**: 01-11 과적재와 "12~13강 생략 가능" 약속 위반(Top 15 A7).

#### 3-1-3. 절벽 해부 (원문 보존 · 출처: 샤드 1 §4 (C1~C22))

> 아래 블록은 샤드 원문입니다. 블록 안의 `§`·`C`·`처방 N` 번호는 해당 샤드의 내부 번호이고, 나머지 절은 부록 A에 있습니다.

#### 4. 난이도 절벽 · 인지 과부하 상세 진단과 완화 처방

> 각 절벽은 **① 위치 → ② 증상(실제 코드) → ③ 왜 막히는가(원인 태그) → ④ 처방** 순서입니다.
> 원인 태그: `[선수지식 공백]` `[미설명 문법]` `[수식·알고리즘 비약]` `[셀 과밀]` `[추상화 점프]` `[범위 폭주]` `[시간 부족]` `[불일치·모순]`

---

##### C1. U01-09 → 01-10 → 01-11: 4~5일차의 개념 폭발과 01-11 과적재

**① 위치**
- `notebooks/unit-01/09_exceptions_and_files.ipynb · 셀4` (`L91-127`, 37줄): `cases = [("…", trigger_value_error), …]` — 함수 객체를 리스트에 담아 반복 호출
- `notebooks/unit-01/10_classes_and_instance_state.ipynb · 셀12` (`L352-392`, 41줄): `class BoundedStampSession(CafeStampSession)` + `super().__init__(...)`
- `notebooks/unit-01/11_modules_typing_async_intro.ipynb · 셀6` (`L141-171`, 31줄): `importlib.util.spec_from_file_location` → `module_from_spec` → `spec.loader.exec_module`
- `notebooks/unit-01/11_modules_typing_async_intro.ipynb · 셀14` (`L408-451`, 44줄): 데코레이터·상속·lambda·`:=`·re 5종을 한 셀에
- 웹: `11-modules-typing-async-intro.html:239-253`(브리지, PRE 44줄). **동적 임포트 셀은 웹 교재에 아예 없음**(`importlib` 0회 등장)

**② 증상**
```python
# 01-11 · 셀14 첫 블록 — 클로저 + *args/**kwargs 전달 + @ 문법을 7줄에 압축
def log_step(fn):
    def wrapped(*args, **kwargs):
        print(f"  [데코레이터 알림] {fn.__name__}() 실행!")
        return fn(*args, **kwargs)
    return wrapped
```

**③ 왜 막히는가**
- `[셀 과밀]` 01-11 한 강에 신규 개념 20개(import 3방식, `__file__`, 동적 임포트, tempfile, dotenv, `os.getenv`, `Any/Optional`, `TypedDict`, `@dataclass`, `field(default_factory)`, 데코레이터, 클로저, 상속, lambda, `:=`, `re.search/sub`, `match.group`). 01~08강 평균은 11개였습니다.
- `[선수지식 공백]` 데코레이터는 "함수도 값이다 → 함수를 받아 함수를 돌려준다 → `@`는 줄임 표기"라는 3단계가 필요한데, 1단계(09강 셀4)가 개념으로 정리되지 않은 채 지나갔습니다.
- `[불일치·모순]` 상속·`super()`를 10강 셀12에서 먼저 쓰고 11강 브리지에서 다시 "부모 설계도를 물려받는다"고 소개합니다(순서 역전).
- `[추상화 점프]` 동적 임포트(`importlib`)는 실무 입문자가 거의 쓰지 않는 메타 프로그래밍입니다. 그런데도 "나만의 모듈 만들기" 체험의 유일한 수단으로 쓰입니다.
- `[불일치·모순]` 파일명은 `11_modules_typing_async_intro`인데 async는 0줄입니다. 결과적으로 async 공백이 03-15 최상위 `await`(C21)로 넘어갑니다.

**④ 처방**
1. **01-11을 2개 강으로 분할**(총 4h → 6h 권장)
   - **11a 모듈과 환경변수(2h)**: import 3방식 → 진짜 `.py` 파일 만들기 → `.env`
   - **11b 타입 힌트와 읽기 문법 브리지(4h)**: `str | None`·`TypedDict`·`@dataclass` → **브리지 7종을 셀 1개씩**
2. **동적 임포트를 "진짜 파일 + 평범한 import"로 교체**(웹·노트북 동시)
   ```python
   # 셀 A — 현재 폴더에 진짜 모듈 파일을 씁니다 (탐색기에서 파일이 보입니다!)
   from pathlib import Path
   Path("my_receipt_utils.py").write_text(
       'DEFAULT_GREETING = "텀블러 감사합니다!"\n'
       'def format_menu_line(menu, krw):\n'
       '    return f"[{menu} | {krw:,}원]"\n',
       encoding="utf-8",
   )
   # 셀 B — 01강부터 써 온 바로 그 import 문으로 불러옵니다
   import my_receipt_utils
   print(my_receipt_utils.format_menu_line("아이스 바닐라라떼", 5000))
   ```
   `importlib`는 "숫자로 시작하는 파일명 임포트" 심화 박스로 내립니다(03-16에서 실제로 필요하므로 그때 재소개).
3. **데코레이터 3단계 워밍업 셀**(브리지 앞에 삽입)
   ```python
   # ① 함수도 변수에 담을 수 있는 '값'입니다 (09강 cases 리스트 기억나죠?)
   def greet(): return "안녕"
   say = greet                 # 괄호 없음 = 호출하지 않고 함수 자체를 담음
   print(say())                # 안녕

   # ② 함수를 받아서 '앞뒤로 무언가를 덧붙인 새 함수'를 돌려주는 함수
   def with_log(fn):
       def wrapped():
           print("[로그] 호출 시작")
           return fn()
       return wrapped
   greet_logged = with_log(greet)
   print(greet_logged())

   # ③ @with_log 는 greet = with_log(greet) 를 줄여 쓴 표기일 뿐!
   @with_log
   def bye(): return "잘 가"
   print(bye())
   ```
   그다음에 `*args, **kwargs`를 덧붙인 원본 `log_step`을 보여 주면 됩니다.
4. **10강 셀12(상속)를 11강 브리지 뒤로 옮기거나** 10강 안에 "상속 3줄 미리보기" 박스를 셀11 앞에 둡니다.
5. **async 미니 브리지 1셀 추가 또는 파일명 정정**: 03-15를 동기로 바꾸지 않는다면(C21 권장안 참고) 11b 브리지에 6줄짜리 맛보기를 둡니다.
   ```python
   import asyncio
   async def brew(menu):          # async def = '기다릴 수 있는 함수'
       await asyncio.sleep(0.1)   # await = 이 줄에서 잠깐 양보하고 기다리기
       return f"{menu} 완성"
   print(await brew("라떼"))       # 주피터 셀은 맨 바깥에서 await를 허용합니다(.py 파일에선 asyncio.run 필요)
   ```

---

##### C2. U01-11 → 01-12/13 과정 B 전환, 그리고 "과정 A는 건너뛰어도 지장 없다"는 약속 위반

**① 위치**
- `12_track_b_strategy_factory.ipynb · 셀6`(`L177-222`, 46줄), `셀12`(`L420-472`, 53줄)
- `13_track_b_adapter_decorator_refactoring.ipynb · 셀4`(`L87-154`, **68줄**), `셀6`(`L197-239`, 43줄, `nonlocal` `L210`)
- 약속 문구: `unit-01/index.html:99-101`, `reading-guide.html:31,40`, `11-modules-typing-async-intro.html:309-312` — "과정 A는 12~13강을 건너뛰어도 Unit 02~06 수강에 지장이 전혀 없습니다"

**② 증상: 과정 B에서만 배우는 문법이 과정 A 경로에 설명 없이 재등장**

| 과정 B에서만 학습 | 과정 A가 처음 마주치는 곳 | 그곳의 설명 수준 |
|---|---|---|
| `@classmethod` (01-12 셀10·12) | `02-07 · 셀8` `@field_validator(...)` 바로 아래 `@classmethod` | 웹 툴팁(`data-tip`) 한 줄뿐(`07-pydantic-structured-output.html:154`) |
| 데코레이터 **적층** 순서 (01-13 셀6) | `02-07 · 셀8` `@field_validator` + `@classmethod` 2겹 | 없음 |
| `**dict` 언패킹 리터럴 (01-13 셀16 `**FORMATTERS`) | `02-09 · 셀4` `{"temperature": t, **{...}}`, `03-13c · 셀6` `{**m, "context_prefix": ...}` | 없음 |
| `time.perf_counter()` (01-13 셀6) | `02-08 · 셀14`, `03-04 · 셀4/6/8` | 없음 |
| `typing.Protocol`·구조적 타이핑 | Unit 02~03 직접 사용은 없음(다만 LangChain `Runnable` 개념 이해에 도움) | — |
| 함수 속성·클로저 `nonlocal` | 03-15·16 `@traceable` 이해 시 배경지식 | 없음 |

**③ 왜 막히는가**
- `[선수지식 공백]` 과정 A 학습자는 공식 안내를 믿고 12~13강을 건너뜁니다. 그런데 Unit 02-07에서 데코레이터 2겹 적층을 처음 봅니다. 01-11 브리지는 데코레이터 1겹만 다룹니다.
- `[셀 과밀]` 과정 B 13강 셀4(68줄)는 `@dataclass`·`Protocol`·외부 API 2종·어댑터 2종·사용 루프를 한 셀에 담아, 경험자에게도 스크롤 부담이 큽니다.
- `[추상화 점프]` 13강 셀6은 클로저+`nonlocal`+`wrapper.get_count = lambda: call_count`(함수 객체에 속성 부착)+`@wraps`+적층을 한 번에 소개합니다.

**④ 처방**
1. **약속을 지키는 방향(권장)**: 01-11b 브리지에 다음 4종을 추가합니다(각 3~5줄 셀).
   - `@classmethod`: "인스턴스 없이 클래스 이름으로 부르는 메서드(`cls`를 받음)"
   - 데코레이터 적층: "아래쪽 데코레이터가 먼저 감싸고, 위쪽이 그것을 다시 감싼다"(양파 그림)
   - `**dict` 언패킹: `base = {"a": 1}; new = {**base, "b": 2}` → `{'a': 1, 'b': 2}`
   - `time.perf_counter()`: "스톱워치 시작/정지 두 번 찍어 빼기"
2. **약속을 고치는 방향(대안)**: 안내 문구를 "02-07·02-09·03-04·03-13c 진입 전에 01-12 셀10과 01-13 셀6만은 꼭 보세요"로 정정합니다.
3. **13강 셀4(68줄) 4분할**
   - 셀4-1: `KitchenTicket`(`@dataclass`)과 `OrderAdapter`(`Protocol`) 규격만 정의 → 빈 규격 출력
   - 셀4-2: `DeliveryAppAPI`·`StoreKioskAPI` 원본 응답을 그대로 `print` → "모양이 이렇게 다르다" 관찰
   - 셀4-3: `DeliveryAppAdapter` 하나만 구현 → 1건 변환 확인
   - 셀4-4: `StoreKioskAdapter` 추가 + `for ad in adapters` 통일 루프
4. **13강 셀6(43줄) 앞에 클로저 워밍업**
   ```python
   def make_counter():
       count = 0
       def tick():
           nonlocal count      # 바깥 함수의 count를 '고쳐 쓰겠다'는 선언
           count += 1
           return count
       return tick
   t = make_counter(); print(t(), t(), t())   # 1 2 3 — 호출 사이에 count가 살아남음
   ```
   그다음 `measure_latency`만 단독 적용 → 확인 → `count_calls` 단독 → 마지막에 적층 순서를 확인합니다.

---

##### C3. U01-14 / 01-15: Git을 subprocess 파이썬 래퍼로 배우는 이중 추상화

**① 위치**
- `14_git_basics_branch_worktree.ipynb · 셀2`(`L38-64`, 27줄): `def run_git(cwd, *args)`(`L54`) — `subprocess.run(["git", *args], cwd=cwd, text=True, capture_output=True, check=True)`
- `15_github_pr_conflict_repro.ipynb · 셀2`(`L38-87`, 50줄), `셀4`(`L171-219`, 49줄), `셀8`(`L360-399`, 40줄)
- 웹: `14-git-basics-branch-worktree.html:53`(PRE 21줄), `15-github-pr-conflict-repro.html:54`(PRE 49줄), `:234`(PRE 40줄)

**② 증상**
- 학습자는 `git add`를 배우는 동시에 `subprocess.run`, `*args` 펼치기, `capture_output`, `check=True`, `res.stdout + res.stderr`, `str.replace(str(SANDBOX_ROOT), "<SANDBOX>")`, `tempfile.TemporaryDirectory()` 객체의 `.name`·`.cleanup()`(09강은 `with` 방식만 배움), `Path.resolve()`를 읽어야 합니다.
- 15강 셀8은 충돌을 해결한다고 하지만 실제로는 **합의안으로 파일 전체를 다시 써서 덮어씁니다**(`write_text(make_mini_ipynb(chunk_size=800, ...))`). 마커 3줄을 직접 지우는 경험이 없습니다.
- 셀4는 Alice(초기화·클론·푸시·브랜치·수정·커밋)와 Bob(클론·수정·커밋·푸시)의 타임라인을 49줄 한 셀에 직렬로 씁니다.

**③ 왜 막히는가**
- `[추상화 점프]` 실무에서 Git은 터미널이나 IDE에서 씁니다. 노트북 래퍼는 안전하지만 "파이썬 코드 읽기"라는 부하를 추가합니다. 과정 A 학습자에게 `subprocess`는 처음 보는 표준 라이브러리입니다.
- `[셀 과밀]` 두 사람의 동시 작업이라는 시간적 개념이 한 셀에 직렬로 쓰여 있어 "누가 언제 무엇을 했는지" 머릿속에서 재구성해야 합니다.
- `[불일치·모순]` 제목은 `branch_worktree`지만 worktree는 미리보기 박스뿐입니다(`14-…html:283-289`).

**④ 처방**
1. **"터미널 정본 + 노트북 검산" 2트랙 구성**: 각 단계의 정본 명령을 터미널 블록으로 먼저 보여 주고, 노트북 셀은 같은 명령을 `run_git(...)`으로 재현한다는 대응표를 셀2 바로 아래에 둡니다.

   | 터미널에서 칠 명령 | 노트북 래퍼 호출 |
   |---|---|
   | `git status -s` | `run_git(alice_repo, "status", "-s")` |
   | `git switch -c feat/prompt-v2` | `run_git(alice_repo, "switch", "-c", "feat/prompt-v2")` |
2. **`run_git` 해설 셀 추가**(줄별 주석 6줄): "`subprocess.run`은 파이썬이 대신 터미널에 명령을 쳐 주는 함수이고, `capture_output=True`는 결과를 화면 대신 변수로 받는다는 뜻"
3. **15강 셀4 3분할 + 3레인 시퀀스 다이어그램**: ①`remote.git` 생성과 Alice 초기 푸시 ②Alice 기능 브랜치 수정 ③Bob 클론·수정·푸시. 다이어그램은 `Alice | remote | Bob` 세로 3레인에 화살표로 push/fetch를 표시합니다.
4. **15강 셀8을 "직접 해결" 4분할로 교체**
   ```python
   # 셀8-1: 충돌난 파일에서 마커 블록을 눈으로 찾기
   text = (alice_repo / "chatbot_config.py").read_text(encoding="utf-8")
   print(text)                                    # <<<<<<< / ======= / >>>>>>> 확인
   # 셀8-2: 합의안 줄만 남기고 마커 3줄을 지우기 (실무에서는 에디터로 직접!)
   resolved = "\n".join(l for l in text.splitlines()
                        if not l.startswith(("<<<<<<<", "=======", ">>>>>>>")))
   # 셀8-3: json.loads()로 ipynb 무결성 검사 → add → commit → push
   # 셀8-4: Bob이 PR 브랜치를 받아 nbconvert 재현
   ```

---

### 3-2. Unit 02 · LLM 원리·Responses API·Streamlit

**요약**: 강의 13편 · 평균 **4.88** · 최고 7.0 (02-09) · S 0건  · M 1건 (02-06(+1.5))

#### 3-2-1. 강의별 전수 표

| 강의 ID | 제목 | 체감 난이도 | 샤드 Δ | 정규화 Δ | 판정 | 최대 셀 / 총 코드 | 신규 개념 | 핵심 병목 요약 |
|---|---|---|---|---|---|---|---|---|
| **02-00** | 단원 도입: 규칙 기반에서 LLM으로 | 2.5 | — | (인덱스) |  | 17 / 20 (웹) | 6 | 후반부 용어(컨텍스트 엔지니어링 4대 축·MCP·HITL)를 첫날 예고해 용어 부담 |
| **02-01** | 언어 모델의 원리와 토큰·과금 | 3.0 | −3.5 | −3.5 (vs 01-15) |  | 22 / 88 | 8 | 무난. per-1M 단가 환산 |
| **02-02** | 트랜스포머와 자기어텐션 | 4.0 | +1.0 | +1.0 |  | 24 / 126 | 11 | **03강보다 먼저 `client.responses.create(instructions, temperature, max_output_tokens)` 사용**. `math.exp(s - max(scores))` 수치 안정화. 인과 마스크 표가 셀4 예시와 불일치 |
| **02-03** | API·SDK와 첫 Responses API | 3.5 | −0.5 | −0.5 |  | 29 / 153 | 12 | `output[0].content[0].text` 중첩 객체, 5종 예외 클래스 |
| **02-04** | 프롬프트 5요소와 통제 비교 | 4.0 | +0.5 | +0.5 |  | 26 / 111 | 7 | 단일 변수 통제 실험이라는 사고방식 |
| **02-05** | 출력 토큰 한도 vs 분량 지시·자료 경계 | 4.0 | 0 | 0 |  | 32 / 152 | 7 | `getattr(resp.incomplete_details, "reason", None)` 미설명(설명은 08강 웹에 처음 나옴) |
| **02-06** | Zero-shot vs Few-shot | **5.5** | **+1.5** | +1.5 | **M** | **63** / 233 | 10 | 정규식 컴파일·캡처 그룹·비탐욕 `(.+?)`·앵커 `^…$`를 63줄 셀에 압축 + 실 LLM 출력에 `assert ok, reason` |
| **02-07** | Pydantic과 구조화 출력 | 5.5 | 0 | 0 |  | 31 / 116 | **14** | `@field_validator`+`@classmethod` 적층, `mode="before"/"after"`, 반환 타입 `"MeetingSchedule"` 문자열 전방 참조 |
| **02-08** | 멀티턴·previous_response_id·스트리밍·내장 도구 | **6.5** | +1.0 | +1.0 |  | 27 / 198 | **15** | 제목(이력·정정)과 달리 4개 주제 병행. 스트리밍 이벤트 루프와 `output→content→annotations` 3중 루프 |
| **02-09** | temperature·입출력·추론 토큰 정산 | **7.0** | +0.5 | +0.5 |  | 49 / 251 | **16** | pandas 첫 등장, `**{...}` 딕셔너리 언패킹, 2026 모델 계보·`reasoning_tokens`·`cached_tokens`·`store=False`·ZDR 운영 지식 과적재 |
| **02-10** | Streamlit ① 텍스트·표·지표 | 4.0 | −3.0 | −3.0 |  | 20 / 60 (앱 94) | 12 | 노트북에서 `st.*`를 실행하면 화면이 안 보이는 패러다임 혼선. 로깅 억제 보일러플레이트. 웹 출력 블록에 ANSI 코드·경고 10여 줄·로컬 절대 경로 노출 |
| **02-11** | Streamlit ② 위젯과 레이아웃 | 4.5 | +0.5 | +0.5 |  | 23 / 63 (앱 148) | 12 | 위젯 8종 반환 타입, `with` 구역 문법 |
| **02-12** | Streamlit ③ Rerun과 session_state | 5.5 | +1.0 | +1.0 |  | 24 / 63 (앱 85) | 7 | 스크립트 전체 재실행이라는 멘탈 모델 전환, 콜백 실행 시점 |
| **02-13** | 첫 Streamlit 멀티턴 챗봇 | **6.5** | +1.0 | +1.0 |  | 23 / 64 (**앱 252**) | 10 | 노트북은 조각 3개만 다루고 실제 앱 252줄(3중 `with`, `try` 안의 `st.rerun()`, `from __future__ import annotations`)은 해설 없음 |

#### 3-2-2. 곡선 형태

01~05는 리셋 후 완만(평균 3.7), 06~09는 범위 폭주 계단(+1.5 → 0 → +1.0 → +0.5), 10~13은 Streamlit 리셋 후 +2.5(13강 앱 252줄)입니다. 02-02는 행렬 수학이 아니라 **API 선사용과 마스크 표 불일치**가 문제입니다.

#### 3-2-3. 절벽 해부 (원문 보존 · 출처: 샤드 1 §4 (C1~C22))

> 아래 블록은 샤드 원문입니다. 블록 안의 `§`·`C`·`처방 N` 번호는 해당 샤드의 내부 번호이고, 나머지 절은 부록 A에 있습니다.

##### C4. U02-02: Q/K/V 수학이 아니라 "API 선사용"과 "표 불일치"가 문제

**① 위치**
- `02_transformer_and_attention.ipynb · 셀2`(`L43-52`): `from openai import OpenAI; client = OpenAI()`
- `· 셀6`(`L172-190`)·셀8·셀10·셀12·셀14: `client.responses.create(model=..., instructions=..., input=..., temperature=0.0, max_output_tokens=60)` 5회
- 웹: `02-transformer-and-attention.html:111-157`(인과 마스크 표: 4행 모두 균등 100%/50%/33.3%/25%)

**② 증상**
- 03강이 "API·SDK 개념과 첫 Responses API 호출"인데, 02강이 `instructions`·`temperature`·`max_output_tokens`를 이미 5번 사용합니다.
- 인과 마스크 표의 4행(`재발급`)은 `25% / 25% / 25% / 25%` 균등인데, 같은 페이지 셀4 softmax 예시는 같은 `재발급` 위치에 `분실해서` 최대 주목도를 부여합니다. 학습자는 "마스크를 씌우면 주목도가 균등해지는가?"라고 오해할 수 있습니다.

**③ 왜 막히는가**
- `[선수지식 공백]` API 키 로드·클라이언트·응답 객체를 배우기 전에 "실험 도구"로 먼저 써서, 원리 이해 수업에 SDK 문법 부하가 끼어듭니다.
- `[불일치·모순]` 같은 예문에 대해 두 수치가 충돌합니다.
- 반면 **Q/K/V 행렬 수학은 없습니다.** 비유(질문지·색인표·내용물)와 softmax 4줄뿐이어서 비전공자에게 적정합니다. 이 항목은 절벽이 아닙니다.

**④ 처방**
1. **API 실험 셀(셀6~14)을 03강 뒤로 이동**하거나, 02강 셀2 위에 "지금은 `responses.create(...)`를 '질문을 보내는 주문서 양식'으로만 보세요. 각 인자의 뜻은 바로 다음 03강에서 배웁니다" 안내 박스를 둡니다.
2. **인과 마스크 표를 셀4 값과 일치**시키거나, 표 캡션에 "모든 점수를 똑같이 0으로 가정했을 때의 마스크 효과만 보여 주는 표입니다"를 명시합니다. 더 좋은 방법은 마스크 적용 softmax를 코드로 보여 주는 것입니다.
   ```python
   scores = [0.4, 2.2, 2.6, 1.0]
   for pos in range(4):                         # pos번째 토큰은 0..pos까지만 볼 수 있음
       visible = scores[: pos + 1]
       w = softmax(visible) + [0.0] * (3 - pos) # 미래 칸은 정확히 0%
       print(tokens[pos], [f"{x:.0%}" for x in w])
   ```

---

##### C5. U02-06 · 셀4: 정규식 + 63줄 셀 + 실 LLM 출력 `assert` (Δ +1.5)

**① 위치**
- `06_fewshot_prompting.ipynb · 셀4`(`L146-208`, **63줄**): `TICKET_PATTERN = re.compile(r"^\[(분실·도난|송금·이체|예적금·금리|기타)\]\s+(.+?)\s+\|\s+긴급도:\s*(높음|보통|낮음)$")`(`L150`)
- `· 셀10`(`L467-522`, **56줄**): 편향 예시 vs 균형 예시 루프 2개를 복붙
- 웹: `06-fewshot-prompting.html:44`(PRE 63줄)

**② 증상**: 한 셀 안에 ①정규식 컴파일 ②검증 함수(`tuple[bool, str]` 반환) ③지시문 조립 함수 ④입력 래퍼 함수 ⑤기본 지침 상수 ⑥예시 데이터 ⑦테스트 문의 ⑧0/1/3-shot 지시문 생성 ⑨이중 루프 API 호출 ⑩`assert ok, reason`이 들어 있습니다.

**③ 왜 막히는가**
- `[미설명 문법]` 과정 A가 본 정규식은 01-11 브리지의 `re.search(r"(\d+)번")`과 `re.sub` 두 줄뿐입니다. 여기서 `^ $` 앵커, `\[ \]` 이스케이프, `\s+`, 알터네이션 그룹, 비탐욕 `(.+?)`, `m.group(2)`가 한꺼번에 등장합니다.
- `[셀 과밀]` 함수 3개·데이터 3종·API 루프가 한 셀에 있어, 실패 시 어디가 문제인지 분리할 수 없습니다.
- `[불일치·모순]` 실 LLM 출력에 `assert`를 걸면 모델 버전이나 날짜에 따라 셀이 `AssertionError`로 멈춥니다. 학습자는 "내가 뭘 잘못했지?"라고 오해합니다.

**④ 처방**
1. **정규식 워밍업 셀(셀4 앞에 3단계)**
   ```python
   import re
   line = "[분실·도난] 카드 분실 정지 요청 | 긴급도: 높음"
   print(re.match(r"\[(.+?)\]", line).group(1))                   # ① 대괄호 안만 꺼내기
   print(re.match(r"\[(.+?)\]\s+(.+?)\s+\|", line).group(2))      # ② 두 번째 칸까지
   print(re.match(r"^\[(.+?)\]\s+(.+?)\s+\|\s+긴급도:\s*(높음|보통|낮음)$", line).groups())  # ③ 전체
   ```
   `.+`와 `.+?`의 차이를 보여 주는 반례 1줄도 덧붙입니다.
2. **셀4 3분할**: (4-1) 정규식과 `validate_ticket_format` + **API 없는** 단위 테스트 4개 → (4-2) `build_fewshot_instructions`로 만든 0-shot/3-shot 지시문 문자열을 `print`로 확인 → (4-3) API 호출 루프
3. **`assert ok` → 부드러운 집계**: `passed += ok` 후 `print(f"형식 통과 {passed}/{len(test_inquiries)}")`. 실패해도 셀이 멈추지 않게 하고 "실패는 모델 출력의 정상 변동"이라고 안내합니다.
4. **셀10 중복 제거**: `def count_elevated(instructions) -> int:` 헬퍼로 두 루프를 1줄씩으로 줄입니다(56줄 → 약 30줄).

---

##### C6. U02-07 · 셀8: Pydantic 검증기 데코레이터 적층

**① 위치**: `07_pydantic_structured_output.ipynb · 셀8`(`L204-234`, 31줄), `model_validator(mode=` `L221`. 웹 `07-pydantic-structured-output.html:143`(PRE 31줄)

**② 증상**
```python
@field_validator("date", "time", "location", "follow_up_question", mode="before")
@classmethod
def blank_to_none(cls, v: object) -> object:
    return (v.strip() or None) if isinstance(v, str) else v

@model_validator(mode="after")
def check_clarification_rule(self) -> "MeetingSchedule":
```

**③ 왜 막히는가**
- `[선수지식 공백]` 과정 A는 `@classmethod`와 데코레이터 적층을 배운 적이 없습니다(C2).
- `[미설명 문법]` `mode="before"/"after"`가 "타입 변환 전/후"라는 파이프라인 개념을 전제합니다. 반환 타입을 문자열 `"MeetingSchedule"`로 쓰는 전방 참조도 설명이 없습니다. `(v.strip() or None)` 관용구도 마찬가지입니다.
- 장점: 셀4(로컬 4대 문법) → 셀6(7줄 첫 성공) 흐름은 모범적입니다. 절벽은 셀8에 국한됩니다.

**④ 처방**
1. **검증 파이프라인 그림 1장**: `원시 입력 → [before 검증기] → 타입 변환/검사 → [after 검증기] → 완성 객체`
2. **셀8 3분할**: (8-1) `@field_validator`만 있는 3필드 스키마로 `" "` → `None` 변환을 로컬에서 확인 → (8-2) `@model_validator`만 있는 스키마로 모순 데이터 차단 확인 → (8-3) 결합한 `MeetingSchedule`
3. **문법 박스**: "`@classmethod`는 Pydantic이 '아직 객체가 만들어지기 전'에 부르기 때문에 `self` 대신 `cls`를 받습니다", "`-> "MeetingSchedule"`처럼 따옴표로 감싸면 '아직 정의 중인 자기 자신 클래스'를 가리킬 수 있습니다", "`x or None`은 x가 빈 문자열이면 None으로 바꾸는 관용구입니다(06강 Truthy/Falsy)"

---

##### C7. U02-08: 제목보다 4배 넓은 범위

**① 위치**: `08_multiturn_conversation.ipynb` 전체(9개 코드 셀, 198줄). 스트리밍 `셀14`(`L974-1000`), 내장 도구 `셀16`(`L1047-1071`, `getattr(ann, "type", "")` `L1062`), 서버 체이닝 `셀12`. 웹 `08-multiturn-conversation.html:23`(제목에 4개 주제), `reading-guide.html:79`·`unit-02/index.html:191-192`(제목·설명은 "이력·정정"만)

**② 증상**: 한 강(4h)에 ①무상태 확인 ②수동 이력 누적·정정 ③슬라이딩 윈도우와 `-0` 슬라이싱 함정·망각 실험 ④`previous_response_id`·`store` ⑤`with client.responses.stream(...) as stream: for event in stream: if event.type == "response.output_text.delta"` ⑥`tools=[{"type": "web_search"}]`·`tool_choice`·`output → content → annotations` 3중 루프가 들어 있습니다.

**③ 왜 막히는가**
- `[범위 폭주]` 목차·학습 가이드는 "멀티턴 이력과 정정"만 예고합니다. 학습자 기대치와 실제 분량이 크게 다릅니다.
- `[미설명 문법]` 스트리밍 이벤트 객체(`event.type`, `event.delta`), `print(..., end="", flush=True)`, `get_final_response()`, 내장 도구 출력의 중첩 구조가 각각 새 멘탈 모델입니다.

**④ 처방**
1. **08a(이력·정정·윈도우, 3h) / 08b(서버 체이닝·스트리밍·내장 도구, 2~3h)로 분할**하거나, 스트리밍은 실제로 필요한 13강 직전(12강 뒤)으로 옮기고 `web_search`는 "선택 심화" 박스로 내립니다.
2. **스트리밍 3단계 셀**
   ```python
   # ① 어떤 이벤트들이 오는지 '종류'만 구경하기
   with client.responses.stream(model=MODEL, input="한 문장 인사") as s:
       print(sorted({e.type for e in s}))
   # ② 글자 조각(delta) 이벤트만 골라 이어 붙이기
   # ③ 마지막에 TTFT 타이머 추가
   ```
3. **내장 도구 출처 파싱 2단계**: 먼저 `[item.type for item in web_resp.output]`와 `web_resp.output[-1].content[0].annotations[:2]`를 그대로 출력해 구조를 보여 준 뒤 3중 루프를 씁니다.
4. **목차·학습 가이드 문구 갱신**: `reading-guide.html:79`와 `unit-02/index.html:191`에 스트리밍·`previous_response_id`·`web_search`를 명시합니다.

---

##### C8. U02-09: 2026 모델 계보와 운영 정책까지 들어간 과적재

**① 위치**: `09_temperature_and_token_accounting.ipynb · 셀4`(`L95-119`, pandas 첫 등장), `셀10`(`L302-350`, 49줄), `셀14`(`L472-508`, 추론 모델, `reason_t =` `L487`), `셀16`(`L554-576`, 캐시). 웹 `09-temperature-and-token-accounting.html:402`, `:464`, `:500-503`

**② 증상**: 신규 개념 16개(로짓, temperature 나눗셈, pandas `DataFrame`, `**{...}` 언패킹, `set` 고유 개수, 누적 N² 성장, `max_output_tokens` vs `usage`, GPT-5/4.1/o 계보, `reasoning={"effort"}`, `output_tokens_details.reasoning_tokens`, `BadRequestError.body`, `cached_tokens`·1,024토큰 기준, KV 캐시, `store=False`·`retrieve` 404, ZDR·오남용 모니터링).

**③ 왜 막히는가**
- `[범위 폭주]` 목차 설명은 "temperature 반복 생성 관찰, 누적 토큰 정산"(`unit-02/index.html:196`)인데, 실제로는 추론 모델 과금과 데이터 보존 거버넌스까지 다룹니다.
- `[미설명 문법]` `rows.append({"temperature": temp, **{f"{k} (%)": v for k, v in probs.items()}})`는 dict 컴프리헨션 + `**` 언패킹 + f-string 키를 한 줄에 겹칩니다.
- `[선수지식 공백]` "KV 캐시"(`L` 셀15 마크다운)는 설명 없이 등장합니다.

**④ 처방**
1. **3분할**: 09a temperature(셀2~7) / 09b 토큰 정산과 눈덩이(셀8~11) / **09c 추론 모델·캐시·store=False는 "심화 읽기" 박스로 축소**(캐시 실측은 03-15에서 이미 다시 다룸)
2. **pandas 워밍업 1셀**: `rows = [{"a": 1}, {"a": 2}]; pd.DataFrame(rows)` → "딕셔너리 리스트를 엑셀 표로 바꾸는 도구"
3. **셀4 한 줄 압축을 3줄로 풀기**
   ```python
   row = {"temperature": temp}
   for tok, pct in probs.items():
       row[f"{tok} (%)"] = pct
   rows.append(row)
   ```

---

##### C9. U02-10 ~ 13: 노트북에서 Streamlit을 가르치는 패러다임 혼선과 13강 앱 격차

**① 위치**
- 모든 Streamlit 노트북 셀2: `for _name in ["streamlit", *logging.Logger.manager.loggerDict.keys()]:`(`10 · L43`)
- `10 · 셀8`(`L556-562`): `AppTest.from_file(...).run(timeout=20)`
- 웹 출력 블록 `10-streamlit-basics-text-display.html:86-130`: `[33m[1m` ANSI 이스케이프 코드, `missing ScriptRunContext!` 경고 10여 줄, 로컬 사용자 홈 절대 경로가 그대로 노출
- `apps/unit-02/03_first_chatbot.py`(252줄): `from __future__ import annotations`(`L16`), `with st.chat_message → with st.spinner → try` 3중 블록, `try` 안의 `st.rerun()`

**② 증상**: 노트북 셀에서 `st.title(...)`을 실행하면 아무 화면도 뜨지 않고 경고만 찍힙니다. 13강 노트북은 64줄(앱 일부 조각 3개)인데 실제 앱은 252줄이며, 대화 렌더링 루프·사이드바·예외 롤백 흐름은 웹 PRE 16줄 요약(`13-streamlit-first-chatbot.html:109`)으로만 다룹니다.

**③ 왜 막히는가**
- `[추상화 점프]` Streamlit은 "스크립트 1행부터 재실행"이 핵심인데, 셀 단위 실행 환경인 노트북에서 보여 주면 멘탈 모델이 오히려 흐려집니다.
- `[미설명 문법]` 로깅 억제 코드는 매 강 반복되지만 한 번도 설명되지 않습니다(`*` 리스트 언패킹, `Logger.manager.loggerDict` 내부 속성).
- `[셀 과밀]` 13강에서 앱 줄 수가 85(02b) → 252로 3배가 됩니다.

**④ 처방**
1. **"터미널 앱이 정본, 노트북은 부품 진열장" 원칙을 10강 첫머리에 명시**하고, 실습 순서를 ①터미널에서 `uv run streamlit run` → ②브라우저 조작 → ③노트북에서 부품 해부로 바꿉니다.
2. **보일러플레이트를 공용 헬퍼로 이동**: `from langchain_lecture import quiet_streamlit_logs; quiet_streamlit_logs()` 1줄(강의 파일 수정이 허용되는 단계에서 반영)
3. **웹 출력 블록 정리**: ANSI 코드·경고·로컬 경로를 지우고 "노트북에서 st.* 를 부르면 이런 경고가 뜨지만 무시해도 됩니다" 한 줄로 대체합니다.
4. **13강 앱 증분 4버전 제공**: `03a_echo_bot.py`(API 없이 따라 말하기, 40줄) → `03b_history.py`(session_state 이력) → `03c_api.py`(Responses API 연결) → `03_first_chatbot.py`(사이드바 지표·incomplete 경고·롤백). 각 버전 차이(diff)를 웹에 표시합니다.
5. **"앱 지도" 표**: 함수·블록별 줄 범위(`init_session_state L54-66`, 사이드바 `L91-146`, 렌더링 `L169-191`, 입력 처리 `L194-252`)를 노트북 셀1 마크다운에 넣습니다.

---


### 3-3. Unit 03 · LangChain·RAG (14~24일차)

**요약**: 강의 19편 · 평균 **6.42** · 최고 8.5 (03-15) · S 1건 (03-07(+2.0)) · M 2건 (03-10(+1.5), 03-13b(+1.5))

#### 3-3-1. 강의별 전수 표

| 강의 ID | 제목 | 체감 난이도 | 샤드 Δ | 정규화 Δ | 판정 | 최대 셀 / 총 코드 | 신규 개념 | 핵심 병목 요약 |
|---|---|---|---|---|---|---|---|---|
| **03-00** | 단원 도입: 환각과 RAG 지도 | 3.0 | — | (인덱스) |  | 19 / 19 (웹) | 8 | 오프라인 색인 vs 온라인 체인 경계 설명이 우수 |
| **03-01** | ChatOpenAI와 메시지 객체 | 4.5 | −2.0 | −2.0 (vs 02-13) |  | 32 / 165 | 13 | SDK↔LangChain 파라미터 이름 불일치(`max_output_tokens`↔`max_tokens`, `output_text`↔`content`↔`.text`), `.bind()` |
| **03-02** | 프롬프트 템플릿 | 4.5 | 0 | 0 |  | 30 / 157 | 12 | `.partial(today=lambda: ...)` 지연 평가 |
| **03-03** | 출력 파서와 LCEL 파이프 | 5.5 | +1.0 | +1.0 |  | 32 / 131 | 10 | 연산자 오버로딩(`__or__`), 내부 구현인 `TextAccessor` 노출, **셀14에서 dict→RunnableParallel 자동 변환을 04강 설명보다 먼저 사용** |
| **03-04** | invoke·batch·stream과 Runnable | **6.5** | +1.0 | +1.0 | Q 일일 누적 +2.0 | 34 / 165 | 10 | **01~04강이 하루(14일차 8h)에 몰림**. 스레드 풀·이터레이터·3종 Runnable 배관 |
| **03-05** | Document와 PDF 로딩·메타데이터 | 5.0 | −1.5 | −1.5 |  | 37 / 207 | 13 | 도메인 전환(3종 PDF × 판본 × 등급, 메타데이터 키 8개). lookahead 정규식은 경미 |
| **03-06** | 청킹 기초와 분할기 원리 | 4.5 | −0.5 | −0.5 |  | 31 / 144 | 9 | 무난(가장 잘 설계된 강의 중 하나) |
| **03-07** | 실전 청킹: 쪽 경계 예외 조항 구출 | **6.5** | **+2.0** | +2.0 | **S** | **62** / 208 | 8 | 구분자 우선순위 × `page_joiner` 상호작용 추론, 62줄 격자 셀, 하드코딩 단언(`neg_chunks[5]`, `== 340`) |
| **03-08** | 임베딩 원리와 의미 유사도 | 6.0 | −0.5 (06 대비 +1.5) | −0.5 |  | 20 / 120 | **14** | LaTeX 수식 3종, `d²=2(1−cosθ)`, numpy(`@`, `axis=1`, `argsort(-x)`)가 한꺼번에 처음 등장 |
| **03-09** | Chroma 저장과 재로딩 | 5.0 | −1.0 | −1.0 |  | 27 / 117 | 9 | HNSW·SQLite 용어, 생성(`from_documents`) vs 재로딩(생성자) API 구분 |
| **03-10** | FAISS 비교와 메타데이터 필터 | **6.5** | **+1.5** | +1.5 | **M** | 36 / 170 | 13 | `chromadb` 네이티브 + LangChain 래퍼 이중 계층, 블랙박스 `NativeFAISSStore`, 메서드명 비대칭 |
| **03-11** | Retriever와 첫 RAG 체인 | 6.5 | 0 | 0 |  | 27 / 161 | 9 | `.assign()` 연쇄에서 dict 키가 눈에 보이지 않게 흐름, MMR `lambda_mult` |
| **03-12** | 판본 인용과 근거 부족 보류 | 7.0 | +0.5 | +0.5 |  | 49 / 254 | 10 | 정규식 2종(문자 클래스·비캡처 그룹) + 튜플 집합 대조 검증기 47줄 |
| **03-13** | 검색 지표 Hit/Recall/MRR | 6.5 | −0.5 | −0.5 |  | 42 / 213 | 10 | 하드코딩 chunk_id 정답표(`..._p1_c009`), `next(gen)`, 수식을 set 연산으로 옮기는 과정 |
| **03-13b** | 하이브리드 검색 BM25 + RRF | **8.0** | **+1.5** | +1.5 | **M** | **81** / 326 | **14** | BM25 IDF·TF 포화 수식 + 한국어 토크나이저 정규식(알터네이션·한글 범위) + RRF 공식 |
| **03-13c** | Contextual Retrieval | **8.0** | 0 | 0 | Q 2h 배정 과밀 | **89** / 306 | 10 | 89·69줄 셀, 청크마다 LLM 호출, LangChain↔OpenAI SDK 혼용, **배정 2시간** |
| **03-14** | FlashRank 재정렬과 2단 결합 | **8.0** | 0 | 0 |  | **61** / 271 | 11 | 2단 가중 RRF 앙상블(`rrf_k=10`, `weights=[1.5, 1.0]`) 매직 넘버, 지표 함수 세 번째 복붙 |
| **03-14b** | 멀티모달 Vision 표·차트 RAG | 7.5 | −0.5 | −0.5 | Q 2h 배정 과밀 | **84** / 330 | 13 | 바이트·base64·Data URI·중첩 Pydantic·멀티모달 입력 배열을 80/84줄 셀에, **배정 2시간** |
| **03-15** | 3종 캐시와 첫 LangSmith Trace | **8.5** | +1.0 | +1.0 | Q 치명적 선수 역전(async) | **84** / 278 | **17** | **최상위 `await`**(async는 Unit 04-05), LangSmith(Unit 06) 선사용, 84줄 폴링 셀, 목차 설명(동기 `list_runs`)과 코드 불일치 |
| **03-16** | 통합: Streamlit RAG 챗봇 | 7.5 | −1.0 | −1.0 |  | 26 / 113 (**앱 507**) | 10 | 507줄 앱에서 새 개념(`contextualize_query`, `@traceable`, `st.empty`) 투입, 13b~14b 기법 미사용, 10강이 경고한 pickle 기반 `FAISS` 래퍼 재등장 |

#### 3-3-2. 곡선 형태

01~04는 하루(14일차 8h)에 +2.0, 05~12는 톱니형(07 **S**, 10 **M**), **13b~15는 8.0~8.5 고원**입니다(13c·14b 각 2h, 153·165줄/h). 15는 async 역전(Top 15 S5), 16은 507줄 앱입니다.

#### 3-3-3. 절벽 해부 (원문 보존 · 출처: 샤드 1 §4 (C1~C22))

> 아래 블록은 샤드 원문입니다. 블록 안의 `§`·`C`·`처방 N` 번호는 해당 샤드의 내부 번호이고, 나머지 절은 부록 A에 있습니다.

##### C10. U03-01 ~ 04: 하루(14일차 8h)에 LangChain 4대 추상화 + 03-03의 선사용

**① 위치**
- 일정: `unit-03/index.html:154-168`("Part 1 LangChain · LCEL (14일차 · 8h)"), 각 강 웹 헤더 "2시간 · 14일차"
- `03_output_parsers_and_lcel_pipe.ipynb · 셀14`(`L383-398`): `explain_to_quiz_chain = {"explanation": explain_chain} | quiz_prompt | llm | StrOutputParser()`(`L392`) — dict 리터럴이 자동으로 `RunnableParallel`이 되는 동작을 04강 셀12(`04 · L633-654`) 설명보다 먼저 사용
- `03 · 셀4/웹 :38`: `TextAccessor`가 `str`의 하위 타입이라는 라이브러리 내부 구현 설명

**② 왜 막히는가**
- `[시간 부족]` 모델 래퍼 → 템플릿 → 파서/파이프 → 실행 인터페이스·Runnable 배관이 2시간씩 같은 날에 몰려 있습니다. Δ 누적 +2.0이 8시간 안에 일어납니다.
- `[선수지식 공백]` 03-03 셀14의 dict→Runnable 변환은 "왜 dict가 파이프에 들어가지?"라는 의문을 남깁니다.
- `[불일치·모순]` `TextAccessor`는 버전에 따라 바뀔 수 있는 내부 구현입니다. 입문자에게는 "str이 아닌가?"라는 불필요한 혼란을 줍니다.

**④ 처방**
1. **일정 재배치**: 03-01+03-02(14일차) / 03-03+03-04(15일차). 05~06강을 하루씩 뒤로 미루고, Part 3의 30h 중 4h를 Part 1로 이동(12강 12h → 8h로도 충분, C16 참조)
2. **03-03 셀14를 03-04 셀12 뒤로 이동**하거나, 셀14 위에 "딕셔너리를 파이프 맨 앞에 두면 각 값이 동시에 실행되어 dict로 모입니다(다음 04강에서 `RunnableParallel`로 정식 학습)" 안내를 둡니다.
3. **`TextAccessor` 문단은 각주로 강등**: "`type(...).__name__`이 `str`이 아니어도 놀라지 마세요. `isinstance(x, str)`가 True이면 문자열로 쓰면 됩니다" 한 줄로 축소

---

##### C11. U03-05: 정규식 표 정규화는 절벽이 아님 — 진짜 부하는 도메인 전환

**① 위치**: `05_pdf_loading_and_metadata.ipynb · 셀12`(`L400-432`, 33줄, `def simple_spec_to_markdown` `L413`), 셀14(메타데이터 8키 태깅)

**② 판정**: 정규식은 `re.sub(r"\)(?=\S)", ") ", ...)` 1개(lookahead)와 `re.match(r"^-\s*\d+쪽\s*-$", s)` 1개뿐이고, 나머지는 `startswith` 매칭입니다. 절벽으로 보기 어렵습니다. 진짜 부하는 **일상 예제 → FreshMarket 3종 PDF × 판본 × 등급, 메타데이터 키 8개**로의 도메인 전환입니다.

**③ 처방**
1. **도메인 카드 1장**(05강 첫 셀 위): P100 v1.0 / P100 v2.0 / B200 v2.0의 핵심 차이(반품 7일/14일/택배비 부과, 보냉백 미지원/지원/미지원, 무료배송 20,000/15,000/30,000원)를 3열 표로 고정해 이후 12개 강에서 계속 참조하게 합니다(현재는 `unit-03/index.html:131-134`에만 있음).
2. lookahead에는 한 줄 주석을 덧붙입니다: "`(?=\S)` = '바로 뒤에 공백이 아닌 글자가 올 때만' (그 글자는 지우지 않고 엿보기만)"

---

##### C12. U03-07 · 셀10: 쪽 경계 격자 실험 (Δ +2.0)

**① 위치**: `07_page_boundary_chunking_lab.ipynb · 셀10`(`L313-374`, **62줄**, `def run_grid_experiment` `L325`, `neg_chunk = neg_chunks[5]` `L369`, `assert hit_b2[0] == 340` `L373`), `셀12`(`L426-461`, 36줄, `page_range` 복원). 웹 `07-page-boundary-chunking-lab.html:129`(PRE 62줄), `:223`(PRE 36줄)

**② 증상**: 격자 8조합 × 2방식(`"\n\n"` vs `"\n"`) × 완결/미완성/분리 3분류를 하나의 함수와 이중 호출, 반례 단언까지 한 셀에서 처리합니다. 셀12는 `last_page` 상태 변수와 "청크가 `[p.`로 시작하지 않으면 앞 쪽을 이어받은 것"이라는 휴리스틱으로 쪽 범위를 복원합니다.

**③ 왜 막히는가**
- `[수식·알고리즘 비약]` "`RecursiveCharacterTextSplitter`는 `\n\n`을 최우선으로 자르므로, 쪽 사이를 `\n\n`으로 이으면 그 자리에서 먼저 잘린다"는 추론을 학습자가 표 결과만 보고 역으로 해야 합니다.
- `[셀 과밀]` 실험 설계·채점·출력 포맷·반례 검증이 한 셀입니다.
- `[불일치·모순]` `neg_chunks[5]`, `== 340` 같은 하드코딩 단언은 라이브러리 버전이 바뀌면 깨지고, 왜 5번·340인지 설명되지 않습니다.

**④ 처방**
1. **장난감 문서 워밍업**(셀10 앞)
   ```python
   toy_pages = ["원칙: 무상 반품.", "단, 해동 시 제외."]
   for joiner in ["\n\n", "\n"]:
       sp = RecursiveCharacterTextSplitter(chunk_size=20, chunk_overlap=8, separators=["\n\n", "\n", " ", ""])
       print(repr(joiner), sp.split_text(joiner.join(toy_pages)))
   ```
   → `"\n\n"`일 때는 쪽 사이에서 먼저 잘리고 `"\n"`일 때는 겹침이 쪽을 넘는 장면을 20자 규모로 먼저 봅니다.
2. **셀10 4분할**: (10-1) `size=340, overlap=120` 단일 실행 + 청크 전부 출력 + 판정 → (10-2) B-2 격자만 루프 → (10-3) B-1 격자로 비교 → (10-4) 반례 점검
3. **하드코딩 단언을 탐색형으로**: `neg_chunk = next(c for c in neg_chunks if KEYWORD_RULE in c.page_content and KEYWORD_EXCEPTION in c.page_content)`
4. **`page_range` 복원 로직은 독스트링이 있는 헬퍼 함수로 분리**하고 입력 3종(`"[p.2]…"`, `"…[p.3]…"`, `"마커 없음"`) → 출력 표를 먼저 보여 줍니다.

---

##### C13. U03-08: 수학 밀도 절벽(06강 대비 +1.5)

**① 위치**: `08_embeddings_and_similarity.ipynb · 셀7`(마크다운 LaTeX 3식), `셀8`(`L201-217`), `셀10`(`sim_matrix = arr @ arr.T` `L260`), `셀12`(`L307-325`). 웹 `08-embeddings-and-similarity.html:98-107`(numpy 4줄 해설은 우수)

**② 왜 막히는가**
- `[수식·알고리즘 비약]` 코사인 공식·L2 공식·`d²=2(1−cosθ)` 항등식이 1,536차원 벡터와 함께 처음 등장합니다. 비전공자에게 "차원·내적·노름"은 고교 수학 이후 처음입니다.
- `[미설명 문법]` numpy를 이 강에서 처음 씁니다. 웹 미니 해설은 좋지만 노트북 셀12 이전(셀6·셀10)에서 이미 `np.array`, `np.linalg.norm(..., axis=1)`, `@`를 사용합니다.

**④ 처방**
1. **2차원 워밍업 셀**(셀6 앞): 종이에 그릴 수 있는 벡터 3개로 시작합니다.
   ```python
   a, b, c = [1, 0], [0.8, 0.6], [0, 1]          # 모두 길이 1
   dot = lambda x, y: sum(i*j for i, j in zip(x, y))
   print(dot(a, b), dot(a, c))                    # 0.8(가까움) vs 0.0(직각)
   ```
   그림: 원 위의 화살표 3개와 각도.
2. **항등식은 숫자로 먼저 확인**: `l2**2`와 `2*(1-cos)`를 나란히 찍고 "같다"를 관찰한 뒤, 식은 "더 알아보기" 접힘으로 둡니다.
3. **numpy 해설 박스를 셀6 직전으로 앞당깁니다**(현재는 셀12 근처).

---

##### C14. U03-10: 이중 API 계층과 블랙박스 `NativeFAISSStore` (Δ +1.5)

**① 위치**: `10_faiss_comparison_and_filters.ipynb · 셀6`(`L143-169`, `chromadb.PersistentClient` `L150`), `셀8`(`L207-225`), `셀10`(`L273-295`). 소스 `src/langchain_lecture/rag_baseline.py:227`(`class NativeFAISSStore`). 웹 `10-faiss-comparison-and-filters.html:38-41`

**② 증상**
- 09강에서 `Chroma.from_documents`를 배웠는데, 10강은 `chromadb.PersistentClient` → `get_or_create_collection` → `chroma_col.add(embeddings=...)` → `Chroma(client=...)` 래퍼 연결이라는 하위 계층으로 내려갑니다.
- `NativeFAISSStore`는 내부 코드를 보여 주지 않습니다. 메서드명도 `similarity_search_by_vector_with_relevance_scores`(Chroma)와 `similarity_search_with_score_by_vector`(FAISS 헬퍼)처럼 비대칭입니다.

**③ 왜 막히는가**
- `[추상화 점프]` "LangChain 래퍼 → 원본 라이브러리 → 다시 래퍼"를 한 강 안에서 오갑니다.
- `[선수지식 공백]` 블랙박스 헬퍼는 "왜 이 함수가 있지?"라는 질문에 답하지 못합니다. pickle 역직렬화 위험도 비전공자에게 낯선 보안 개념입니다.

**④ 처방**
1. **raw FAISS 4줄 워밍업**(셀8 앞)
   ```python
   import faiss, numpy as np
   index = faiss.IndexFlatL2(1536)          # 1,536칸짜리 빈 서랍장
   index.add(np.array(doc_vectors, dtype=np.float32))
   D, I = index.search(np.array([q_vec], dtype=np.float32), 3)
   print(I[0], D[0])                        # 가까운 3개의 '번호'와 '거리'만 돌려줌 → 원문은 우리가 따로 보관해야!
   ```
   → "그래서 원문과 메타데이터를 JSON으로 따로 저장하는 헬퍼(`NativeFAISSStore`)가 필요하다"로 동기를 연결합니다.
2. **`NativeFAISSStore` 핵심 30줄을 접힘 블록으로 웹에 공개**합니다.
3. **네이티브 `chromadb` 경로는 "공정 비교 실험용 부록"으로 강등**하고, 본류는 09강과 같은 LangChain API를 유지합니다.

---

##### C15. U03-11 · 셀12: `.assign()` 연쇄의 보이지 않는 dict 흐름

**① 위치**: `11_retriever_and_rag_context.ipynb · 셀12`(`L374-391`, `assign(context` `L375`). 웹 `11-retriever-and-rag-context.html:126-134`(키 확장 3단계 해설은 좋음)

**② 증상**
```python
rag_with_sources = (
    RunnableParallel(docs=p100_v2_retriever, question=RunnablePassthrough())
    .assign(context=lambda x: format_docs_with_citations(x["docs"]))
    .assign(answer=rag_prompt | llm | StrOutputParser())
)
```
`rag_prompt`가 4키 dict 중 `context`와 `question`만 골라 쓰고 `docs`는 무시한다는 사실이 코드에 드러나지 않습니다.

**③ 왜 막히는가**: `[추상화 점프]` 데이터가 "보이지 않는 dict"로 흐릅니다. `lambda x: x["docs"]`의 `x`가 무엇인지 디버깅 수단이 없습니다.

**④ 처방**
1. **장난감 `.assign` 셀**(셀12 앞)
   ```python
   from langchain_core.runnables import RunnablePassthrough
   demo = RunnablePassthrough.assign(double=lambda x: x["n"] * 2).assign(msg=lambda x: f"{x['n']}의 두 배는 {x['double']}")
   print(demo.invoke({"n": 21}))   # {'n': 21, 'double': 42, 'msg': '21의 두 배는 42'}
   ```
2. **"엿보기(tap)" 부품**: `peek = RunnableLambda(lambda x: (print("현재 키:", list(x)), x)[1])`를 각 단계 사이에 끼워 키 목록을 출력합니다.
3. **그림**: dict 상자가 단계마다 칸이 하나씩 늘어나는 3컷 다이어그램

---

##### C16. U03-12 · 셀8: 정규식 기반 4요소 인용 검증기

**① 위치**: `12_version_citation_and_abstain.ipynb · 셀8`(`L258-304`, 47줄, `CITATION_RE` `L259`), `셀16`(`L596-644`, 49줄). 웹 `12-version-citation-and-abstain.html:91`(PRE 47줄)

**② 증상**: `CITATION_RE`(문자 클래스 `[A-Za-z0-9_.-]+`, 알터네이션, `\d+\.\d+`)와 `CANDIDATE_BRACKET_RE`(부정 문자 클래스 `[^\]]*`, 비캡처 그룹 `(?:…)`)를 동시에 쓰고, 튜플 집합 대조와 `all(... for ...)` 4중 조건으로 판정합니다.

**③ 왜 막히는가**: `[미설명 문법]` 정규식 누적 계단의 3번째 단(C5→C11→C16→C17). `[셀 과밀]` 파서·검증기·단위 테스트가 한 셀입니다. 반대로 12강 배정은 **12시간**(19~20일차)으로 Unit 03 최장이라 시간은 충분합니다.

**④ 처방**
1. **정규식 없이 먼저 파싱**(워밍업)
   ```python
   block = "[freshmarket_p100_guide_v2.pdf | P100 | v2.0 | 1쪽]"
   src, model, ver, page = [p.strip() for p in block.strip("[]").split("|")]
   print(src, model, ver, int(page.rstrip("쪽")))
   ```
   그다음 "그런데 답변 문장 속에서 이런 블록을 '찾아내려면' 정규식이 필요하다"로 연결합니다.
2. **셀8 3분할**: 파서(`parse_citation_blocks`) → 검증기(`verify_answer_citation`) → 단위 테스트 4개
3. **12강의 남는 시간을 앞쪽 절벽에 재배분**: 12시간 중 4시간을 03-01~04(C10) 또는 13c·14b(C18·C20)로 옮깁니다.

---

##### C17. U03-13b: BM25 수식 + 정규식 토크나이저 + RRF (Δ +1.5)

**① 위치**: `13b_hybrid_search_bm25_and_rrf.ipynb · 셀4`(`L127-173`, 47줄, `TOKEN_PATTERN` `L132`), `셀8`(`L293-329`, 37줄, RRF), `셀10`(`L366-446`, **81줄**, 평가셋 데이터 + 지표 함수 재정의). 웹 `13b-hybrid-search-bm25-and-rrf.html:31-33`(개념 돋보기 우수), `:47`(PRE 47줄)

**② 증상**
```python
TOKEN_PATTERN = re.compile(
    r"제\d+조(?:의\d+)?|\d+(?:,\d{3})*(?:항|호|쪽|일|년|월|시간|원|%)|[A-Za-z0-9]+(?:[-/.][A-Za-z0-9]+)*|[가-힣]+"
)
...
self.idf = {t: math.log(1 + (len(docs) - f + 0.5) / (f + 0.5)) for t, f in df.items()}
...
denom = tf + self.k1 * (1 - self.b + self.b * dl / self.avgdl)
score += self.idf.get(qt, 0.0) * (tf * (self.k1 + 1)) / denom
```

**③ 왜 막히는가**
- `[수식·알고리즘 비약]` IDF 로그식·TF 포화·문서 길이 정규화를 손으로 계산해 본 경험 없이 클래스 구현으로 바로 들어갑니다.
- `[미설명 문법]` 4개 알터네이션·비캡처 그룹·수량자 `{3}`·한글 범위 `[가-힣]`이 한 줄에 있습니다. `collections.Counter`와 `math.log`도 처음입니다.
- `[셀 과밀]` 셀10의 81줄 중 약 55줄은 평가셋 데이터이고, 나머지는 13강에서 이미 정의한 지표 함수의 **재정의**입니다(13·13b·14강 3회 복붙).
- `[불일치·모순]` 13b의 `SimpleBM25Retriever`는 `search_with_score`만 있는데, 13c·14강은 `rag_baseline`에서 가져와 `.search(..., allowed_ids=...)`를 호출합니다. API가 조용히 바뀝니다.

**④ 처방**
1. **손계산 워밍업**(셀4 앞)
   ```python
   from collections import Counter
   docs = ["반품 14일 반품", "보냉백 회수", "반품 7일"]
   tf = [Counter(d.split()) for d in docs]
   print(tf[0]["반품"])                                   # TF: 문서 0에 '반품'이 2번
   df = sum("반품" in t for t in tf); print(df)            # DF: '반품'이 든 문서 3개 중 2개
   import math; print(math.log(1 + (3 - df + 0.5) / (df + 0.5)))   # 흔한 단어일수록 IDF가 작다
   ```
   그다음 "같은 단어가 100번 나와도 점수가 100배가 되지 않게 꺾어 주는 장치(k1)" 그래프를 보여 줍니다.
2. **토크나이저는 "입력 → 출력 표"로 먼저 공개하고 정규식은 접힘**: `"제4조의2 시행"` → `['제4조의2', '시행']`, `"1588-0100번으로"` → `['1588-0100', '번']` 등 6행
3. **RRF 손계산 표**: BM25 순위 `[A, B, C]`, Vector 순위 `[B, D, A]`일 때 `1/(60+r)` 합을 표로 채우기
4. **셀10 다이어트**: 평가셋은 `data/eval/hybrid_eval_set.json`으로, 지표 함수는 `langchain_lecture.retrieval_metrics`로 분리 → 셀10은 약 10줄(로드 + 무결성 검사)
5. **API 전환 고지**: 13c 셀8 위에 "13b에서 만든 클래스를 `rag_baseline`에 옮기면서 `.search()`(점수 없이 문서만)와 `allowed_ids`(허용 목록 필터)를 추가했습니다" 2줄

---

##### C18. U03-13c: 가장 무거운 노트북에 2시간 배정

**① 위치**: `13c_contextual_retrieval_chunk_enrichment.ipynb · 셀2`(`L39-107`, **69줄**, `CORPUS_SPECS` `L59`), `셀6`(`L227-280`, 54줄, `def build_contextual_chunks` `L236`), `셀12`(`L476-564`, **89줄**, `contextual_eval_set` `L485`). 웹 헤더 "2시간 · 13c강"(`13c-…html:19`), `:202`(PRE 89줄)

**② 증상**: 총 코드 306줄, 셀당 평균 44줄(Unit 03 최대). 셀2는 imports 13줄 + 코퍼스 사양 + 정제 함수 + 병합·청킹 루프, 셀6은 청크마다 `client.responses.parse`를 호출(수십 회 API 호출, 비용·지연), 셀12는 평가셋 8문항 데이터 + `find_chunk_id` + `eval_mode` + lambda 4종 모드 + 단언입니다. 01~12강은 LangChain `ChatOpenAI`를 썼는데 이 강은 OpenAI SDK `client.responses.parse`로 돌아갑니다.

**③ 왜 막히는가**: `[시간 부족]` 2시간 안에 코드 읽기와 API 대기(청크 수만큼)까지 끝내기 어렵습니다. `[셀 과밀]` 89줄 셀. `[추상화 점프]` LangChain → SDK 전환 이유가 설명되지 않습니다.

**④ 처방**
1. **배정 시간을 최소 4시간으로**(12강에서 2h, 13b에서 1h 차감 등)
2. **셀2 3분할**: 코퍼스 사양 표 → 머리글 정제 함수 + 단위 테스트 → 병합·청킹 루프
3. **셀6 비용 가드**: 처음에는 청크 3개만 처리하는 `DEMO_LIMIT = 3` 스위치, 전체 결과는 `data/cache/contextual_prefix_u03_13c.json`에 저장·재사용
4. **셀12 다이어트**: 평가셋 JSON 분리, `eval_mode`는 공용 지표 모듈 사용 → 약 25줄
5. **SDK 전환 이유 1줄**: "구조화 출력 + 사용량(`usage`)을 한 번에 받기 위해 07강의 `responses.parse`를 다시 씁니다. LangChain의 `with_structured_output`으로도 똑같이 할 수 있습니다"

---

##### C19. U03-14: 2단 가중 RRF 앙상블의 매직 넘버

**① 위치**: `14_reranking_with_flashrank.ipynb · 셀2`(`L39-96`, 58줄: imports + 평가셋 + 하드코딩 정답표 `L70`), `셀4`(`L131-191`, 61줄: 지표 함수 재정의 + Ranker + 재정렬 함수 + 색인), `셀10`(`L421-475`, 55줄: `def hybrid_rrf_candidates` `L425`, `rrf_fuse([h10, flashrank_rerank(...)], rrf_k=10, weights=[1.5, 1.0])`). 웹 `14-reranking-with-flashrank.html:44`(PRE 61줄), `:146`(PRE 55줄)

**② 왜 막히는가**
- `[수식·알고리즘 비약]` 13b에서 `rrf_k=60`을 "완충 쿠션"이라고 배웠는데 14강은 `rrf_k=10`, 가중치 `1.5:1.0`을 근거 없이 씁니다. "리랭커로 순위를 정밀화한 뒤 다시 원래 순위와 섞는다"는 2단 재융합은 업계 표준 교과 내용이라기보다 이 코퍼스에 맞춘 튜닝입니다.
- `[셀 과밀]` 셀4는 13강 지표 함수 6개를 세 번째로 재정의한 뒤 본론에 들어갑니다.

**④ 처방**
1. **본류는 "Hybrid → FlashRank 덮어쓰기"까지**, 2단 재융합은 "실험 노트: 이 데이터에서 한국어 코드 문항이 밀리는 문제를 이렇게 보완했다" 심화 박스로 분리
2. **매직 넘버 근거 표(ablation)**: `rrf_k ∈ {10, 30, 60}` × `weights ∈ {1:1, 1.5:1, 2:1}`의 Hit@3 표를 미리 계산해 보여 주고 "왜 이 조합을 골랐는지"를 숫자로 제시
3. **셀4 = 지표 모듈 import 1줄 + Ranker + 재정렬 함수**(약 25줄)

---

##### C20. U03-14b: base64 Vision RAG의 80/84줄 셀과 2시간 배정

**① 위치**: `14b_multimodal_vision_pdf_table_chart_rag.ipynb · 셀6`(`L194-273`, **80줄**, `class FeeScheduleRow` `L195`), `셀8`(`L325-408`, **84줄**, `def load_pdf_as_documents_pypdf` `L326`). 웹 헤더 "2시간"(`14b-…html:19`), `:31-32`(base64 해설 우수), `:90`(PRE 80줄)

**② 증상**: 셀6은 ①Pydantic 3종(중첩 `List[FeeScheduleRow]`) ②base64 인코딩·Data URI ③`input=[{"role": "user", "content": [{"type": "input_text", ...}, {"type": "input_image", "image_url": ..., "detail": "high"}]}]` 4단 중첩 입력 ④Markdown 표 조립 ⑤단언을 한 셀에 담습니다. 셀8은 페이지 로더 함수·차트 Document·표 Document·로딩 2회를 한 셀에 담습니다.

**③ 왜 막히는가**: `[선수지식 공백]` "이진 바이트 vs 텍스트"는 비전공자에게 낯섭니다(`BytesIO`, `PIL`). `[셀 과밀]` 80/84줄. `[시간 부족]` 2시간.

**④ 처방**
1. **바이트 워밍업 3줄**
   ```python
   raw = "카".encode("utf-8"); print(raw)                    # b'\xec\xb9\xb4' — 사람이 못 읽는 바이트
   import base64; b64 = base64.b64encode(raw).decode(); print(b64)   # '7Lm0' — JSON에 넣을 수 있는 안전한 글자
   print(base64.b64decode(b64).decode("utf-8"))              # 다시 '카'
   ```
2. **셀6 5분할**: 스키마 3종 → Data URI 만들기(앞 60자만 출력) → 멀티모달 입력 리스트를 `print(json.dumps(..., ensure_ascii=False)[:300])`로 구조만 확인 → API 호출 → Markdown 표 조립·단언
3. **셀8 3분할**: 로더 헬퍼 → 차트 Document → 표 Document + 코퍼스 구성
4. **배정 시간 4시간 이상**

---

##### C21. U03-15 · 셀10: async 선사용(치명적 선수지식 역전) + LangSmith 선사용

**① 위치**: `15_three_caches_and_first_trace.ipynb · 셀10`(`L357-440`, **84줄**), `page = await ls_client.runs.query(...)`(`L416`). 비교 기준: `reading-guide.html:34`("async/await 비동기 입문 ... 독립 레슨으로 배정"), `reading-guide.html:128`(Unit 04-05 "초보자를 위한 async/await"), `unit-03/index.html:227`("동기 `Client.list_runs()` 첫 Trace 해부"). 웹 `15-three-caches-and-first-trace.html:170`(PRE 84줄) — **페이지 어디에도 async/await 설명 없음**

**② 증상**: 한 셀에 ①LangSmith 세션 구성(숨은 헬퍼 `configure_langsmith_session`) ②Chroma 색인 ③LCEL RAG 체인 조립 ④`uuid.uuid4()` run_id ⑤`with ls.tracing_context(...)` ⑥`wait_for_all_tracers()`·`flush()` ⑦**최상위 `await`** 폴링 루프(8회 × `time.sleep(1.2)`) ⑧`next((r for r in trace_runs if r.is_root or r.parent_run_id is None), None)` ⑨결과 출력이 있습니다. 셀8의 `SimpleNamespace` 모킹도 설명이 없습니다.

**③ 왜 막히는가**
- `[선수지식 공백]` `await`는 `.py` 스크립트에서는 문법 오류이고, 주피터에서만 최상위 사용이 허용됩니다. 학습자가 이 코드를 앱으로 옮기면 즉시 실패합니다.
- `[불일치·모순]` 목차는 "동기 `Client.list_runs()`"라고 쓰고 코드는 비동기 클라이언트를 씁니다. reading-guide의 "선수지식 역전 없음" 약속도 깨집니다.
- `[범위 폭주]` LangSmith Trace 구조(Root/Child Run, run_type)는 Unit 06의 주제입니다. "캐시 3종" 강의 안에 "관측성 도구 첫 사용"이 들어 있어 주제가 둘로 갈립니다.

**④ 처방**
1. **(권장) 동기 API로 교체**: 목차 설명과 일치시킵니다.
   ```python
   from langsmith import Client
   client = Client()
   runs = list(client.list_runs(project_name=TRACE_PROJECT, trace_id=run_id))
   ```
   폴링 루프는 `fetch_trace_tree(run_id, retries=8)` 헬퍼로 숨기고 "클라우드 수집에 몇 초 걸려서 재시도한다" 한 줄만 남깁니다.
2. **(대안) async 유지 시** 셀10 위에 C1-④의 6줄 async 브리지 + "주피터 전용 문법, 앱에서는 `asyncio.run(...)` 필요, Unit 04-05에서 정식 학습" 경고 박스
3. **셀10 5분할**: 색인 → 체인 → 추적 실행 → Trace 조회(헬퍼) → 결과 해석
4. **주제 분리**: 15강을 "3종 캐시"(캐시 실측 + 캐시 키 + 세션 격리)로 좁히고, Trace 해부는 Unit 06-01 도입 실습으로 이동하거나 "미리 보기(선택)"로 표시

---

##### C22. U03-16: 507줄 캡스톤 앱과 레슨 정합성 붕괴

**① 위치**: `apps/unit-03/01_rag_chatbot.py`(507줄): `FlashrankRerank`(`L14`), `from langchain_community.vectorstores import FAISS`(`L16`), `def contextualize_query`(`L218`), `@traceable` 3곳, `st.empty()`(`L407`). 노트북 `16 · 셀2`(`L54-79`, `importlib` 동적 임포트 `L70`). 웹 `16-streamlit-rag-chatbot.html:31-33`

**② 증상**
- **새 개념이 캡스톤에서 처음 등장**: 대화 이력 기반 질의 재작성(`contextualize_query`, Unit 05-11 주제), `@traceable` 중첩(Unit 06-01 주제), `st.empty()` 자리표시자, `st.stop()`, `@st.cache_data`(Unit 02에서는 `cache_resource`만 배움)
- **배운 기법을 안 씀**: 13b(BM25+RRF), 13c(Contextual), 14b(Vision)를 앱이 사용하지 않습니다.
- **배운 원칙과 충돌**: 10강은 pickle 기반 `FAISS` 래퍼의 역직렬화 위험을 이유로 `NativeFAISSStore`를 만들었고, 14강은 "레거시 래퍼 없이 공식 `Ranker`"를 강조했는데, 앱은 `langchain_community`의 `FAISS`·`FlashrankRerank` 래퍼를 씁니다(웹이 "간결하게 조합했다"고 언급하지만 10강 경고와의 관계는 설명하지 않음).

**③ 왜 막히는가**: `[셀 과밀]` 노트북 113줄 → 앱 507줄. `[불일치·모순]` "어느 쪽이 정답인가?"라는 혼란. `[선수지식 공백]` 질의 재작성은 아직 배우지 않은 개념입니다.

**④ 처방**
1. **"앱 지도" 셀 추가**: 함수별 줄 범위·역할·"몇 강에서 배운 것인지"를 표로
   | 함수 | 줄 | 역할 | 연결 강의 |
   |---|---|---|---|
   | `load_and_split_pdfs` | 100~144 | `@st.cache_data` 청킹 | 05·06·15강 |
   | `build_vectorstore` | 145~160 | `@st.cache_resource` 색인 | 09·10·15강 |
   | `retrieve_documents` | 161~195 | 검색/FlashRank | 11·14강 |
   | `contextualize_query` | 217~243 | **신규: 후속 질문 재작성** | (Unit 05-11 예고) |
   | `run_rag_turn` | 244~308 | 1턴 전체 + `@traceable` | 11·12강 + Unit 06 예고 |
2. **질의 재작성 워밍업 셀**(셀7 앞): `"그럼 구약관은?"`을 그대로 검색했을 때의 Top-3와 재작성 후 Top-3를 나란히 출력해 필요성을 먼저 체감시킵니다.
3. **정합성 결정**: (a) 앱을 레슨과 맞추기(`NativeFAISSStore`·native `Ranker`·선택적 Hybrid 토글) 또는 (b) 웹 `:31` 래퍼 대응 단락에 "10강의 pickle 경고는 '남이 준 파일을 읽을 때' 위험이고, 이 앱은 실행할 때마다 자기 색인을 메모리에 새로 만들기 때문에 안전하다"를 명시
4. **증분 앱**: `01a_rag_minimal.py`(검색+생성 120줄) → `01b_citations.py`(인용·보류 패널) → `01c_rerank_cache.py`(재정렬·캐시) → `01_rag_chatbot.py`(멀티턴·트레이스)

---


### 3-4. Unit 04 · 에이전트 워크플로 패턴 (25~29일차)

**요약**: 강의 11편 · 평균 **5.45** · 최고 7.5 (04-06) · S 1건 (04-08(+2.0)) · M 3건 (04-02(+1.5), 04-06(+1.5), 04-10(+1.5))

#### 3-4-1. 강의별 전수 표

| 강의 ID | 제목 | 체감 난이도 | 샤드 Δ | 정규화 Δ | 판정 | 최대 셀 / 총 코드 | 신규 개념 | 핵심 병목 요약 |
|---|---|---|---|---|---|---|---|---|
| **04-00** | Unit 04 인덱스(워크플로 vs 에이전트) | 2.5 | −2.5 | (인덱스) |  | — | 4 | 개념 지도. Building Effective Agents 인용 ✓ |
| **04-01** | 프롬프트 체이닝① 단계 분리 | 4.0 | +1.5 (−1.0) | −3.5 (vs 03-16) | Q 패러다임 스윙(LangChain→SDK) | 66 / 234 | 6 | lookaround 정규식 무설명(idx5 L6), HTML "7가지" vs 노트북 "8가지" 제약 불일치, **단일 호출도 3/3 통과**해 동기 부여 실패 |
| **04-02** | 체이닝② 중간 출력 검사 | 5.5 | +1.5 | +1.5 | **M** | **107** / 307 | 8 | idx5 107줄에 6개 개념(lookaround+`re.escape`, 중첩 `all(any(...))`, 파라미터화 스펙, 감사, 메타테스트), idx7 86줄에 01강 코드 **개명 재선언** |
| **04-03** | 라우팅① 구조화 의도 분류 | 4.0 | −1.5 | −1.5 |  | 44 / 173 | 5 | 편안. `confidence`가 자기보고값(미보정)임을 경고하지 않음 |
| **04-04** | 라우팅② 분기 실행·재질문 | 5.0 | +1.0 | +1.0 |  | **115** / 326 | 6 | idx3 115줄 중 ~65줄이 03강 복붙, idx5 96줄은 거의 동일한 핸들러 4개 |
| **04-05** | 병렬화 기초 `async/await` | 6.0 | +1.0 | +1.0 |  | 50 / 170 | **10** | **과정 최초 비동기**. 스캐폴딩은 우수하나 개념 10개/1일. Semaphore(4)에 작업 4개 → 제한 효과가 안 보임 |
| **04-06** | 병렬화 실전·부분 재시도 | **7.5** | +1.5 | +1.5 | **M** | **114** / 395 | 9 | 클로저(미학습)·코루틴 1회용·`lambda` 팩토리·백오프·`return_exceptions`·`all([])` 함정을 05강과 **같은 날** 투입. ≥55줄 셀 3개 |
| **04-07** | 오케스트레이터① 동적 계획 | 4.5 | −3.0 | −3.0 |  | 37 / 172 | 5 | 휴지기. 중첩 스키마 `List[SubTask]` 첫 등장(완만) |
| **04-08** | 오케스트레이터② 워커·합성 | 6.5 | +2.0 | +2.0 | **S** | 71 / 231 | 5 | 3패턴 통합 부하. 07강 `clamp_plan` 미재사용·`plan_subtasks` **같은 이름 다른 시그니처(동기→비동기·3튜플)** |
| **04-09** | 평가자–최적화① 루프 | 5.0 | −1.5 | −1.5 |  | 64 / 190 | 5 | 토큰 경계 함수 **3번째 철자**, `force_weak_first` 시험용 스위치가 생성기 내부에 |
| **04-10** | 평가자–최적화② 종료 조건 | 6.5 | +1.5 | +1.5 | **M** | **191** / 322 | 7 | 09강 코드 **개명 재작성** + 9-파라미터 루프. 점수 클램프(`min(score,60)`)가 정체 감지를 "보장"하는 인공물 |
| **04-11** | Streamlit 워크플로 인스펙터 | 5.5 | −1.0 | −1.0 |  | **113** / 254 | 7 | 노트북 `WorkflowStep` vs 앱 `StepRecord` 이중 모델, **앱이 5패턴 중 3개만 포함**(병렬·오케스트레이터 없음) |

#### 3-4-2. 곡선 형태

**오후 절벽 톱니형**: 25일 +1.5, 26일 +1.0, 27일 +1.5(비동기 첫날), 28일 +2.0, 29일 +1.5로 짝수(오후) 강의마다 오릅니다. 04-01은 03-16 대비 수치상 −3.5지만 **LangChain → 원시 SDK 패러다임 스윙**을 설명하지 않습니다(Q).

#### 3-4-3. 절벽 해부 (원문 보존 · 출처: 샤드 2 §3 (C-01~C-18))

> 아래 블록은 샤드 원문입니다. 블록 안의 `§`·`C`·`처방 N` 번호는 해당 샤드의 내부 번호이고, 나머지 절은 부록 B에 있습니다.

#### 3. 난이도 절벽 정밀 분석 (Cliff-by-Cliff) — 위치 · 원인 · 처방

> 표기: `notebooks/unit-0X/NN_*.ipynb idxI code#C LN` / HTML은 `web/pre-mid/unit-0X/NN-*.html LN`

##### C-01. `Unit 03-16 → Unit 04-01` 전환부: "LangChain 졸업 직후 원시 SDK로 회귀"

- **위치**: `web/pre-mid/unit-03/16-streamlit-rag-chatbot.html` L208-213(“다음 Unit 04에서…”) → `notebooks/unit-04/01_single_call_vs_prompt_chaining.ipynb idx3 code#2`(`from openai import OpenAI`, `client.responses.parse`).
- **왜 막히는가**
  - 학생은 Unit 03에서 `ChatOpenAI` + `|` 파이프에 막 익숙해졌는데, Unit 04는 Unit 02 스타일 `client.responses.create(instructions=, input=)`로 돌아갑니다. "LangChain을 왜 버렸지?"라는 질문에 강의가 답하지 않음(인덱스 L25에 "OpenAI SDK"라고만 기술).
  - 01강 동기부여 실험이 **실패를 재현하지 못함**: HTML L298-299 실측 결과 단일 호출도 `3/3` 통과. 그런데 체이닝은 지연 2.6배·토큰 4.3배(L303). 학생은 "체이닝이 비싸기만 하다"로 결론 낼 위험. 게다가 체이닝 출력에 `일시: 추후 공지`(L228)라는 **원문에 없는 환각**이 섞였는데 감사기는 PASS.
  - 제약 개수 불일치: HTML L37-38 "7가지" vs 노트북 idx2 "8가지".
- **완화 처방**
  1. **전환 브리지 박스(5줄)** 신설: "Unit 03의 `ChatOpenAI(...).invoke` ↔ Unit 04의 `client.responses.create`, `with_structured_output` ↔ `responses.parse(text_format=)` 1:1 대응표 + 왜 SDK를 직접 쓰는가(프레임워크 없이 패턴의 뼈대를 보기 위해, Unit 05에서 다시 LangChain으로 승격)".
  2. **실패가 확실히 나는 스트레스 입력** 추가: `max_chars=120`, 제약 10개 버전 `RAW_REQUEST_HARD`로 단일 호출 실패율을 보여 준 뒤 체이닝 비교(기존 셀 뒤 8줄 추가).
  3. 체이닝 결과의 `추후 공지` 환각을 "감사기가 못 잡는 실패"로 **명시적 관찰 포인트**화 → 02강·09강(LLM 평가자)로 가는 동기.
  4. HTML 제약 개수 "8가지"로 통일.

##### C-02. `04-02` idx5 (107줄): 정규식 lookaround + 극성 감사기 + 파라미터화를 한 셀에

- **위치**: `notebooks/unit-04/02_chaining_intermediate_debugging.ipynb idx5 code#3` (L7-15 `contains_exact_token`, L18-30 `check_policy_direction`, L34-44 `ExpectedAuditSpec`, L47-60 `DEFAULT_SPRING_SPEC`, L63-85 `audit_draft`, L88-98 `print_audit`, L101-107 메타테스트). HTML `02-chaining-intermediate-debugging.html` L98-204.
- **왜 막히는가**
  - `(?<![A-Za-z0-9])`(부정 후방탐색)·`re.escape`·`token[0].isalnum()` 조건부 접두사가 **한 줄에** 결합(L12-14). Unit 01 브리지는 `\d+`까지만.
  - `check_policy_direction` L26: `all(any(alt in text for alt in kw.split("|")) for kw in subject_keywords)` — **중첩 제너레이터 + 파이프(`|`)를 정규식처럼 보이지만 실제로는 `str.split` 구분자로 사용**. 바로 위가 정규식 함수라 학생은 `|`를 정규식 OR로 오해.
  - idx7(86줄)은 01강의 `NoticeRequirements`/`step1_extract`를 **`ExtractedRequirements`/`step1_extract_requirements`로 개명해 재선언**하고, `RAW_REQUEST`에서 **전화번호를 조용히 삭제**(01강엔 있음) → HTML 미션 L405가 "왜 문의번호가 빠졌나"를 묻는데, 원인이 "메모 자체가 바뀌어서"임을 학생이 알아채기 어려움.
  - `model_copy(update=...)`(idx9 L17) 무설명.
- **완화 처방 (셀 분해 설계)**
  - **3-A 워밍업 미니 셀(신규, 10줄)**: `re.search(r"SPRING", "SPRING10")` vs `re.search(r"SPRING(?![0-9])", ...)` 두 줄 대조 + `re.escape("25,000원")` 출력. "뒤에 숫자가 붙으면 안 된다"를 시각적으로 먼저.
  - **3-B 분해**: idx5 → ① `contains_exact_token`+반례 assert(20줄) ② `check_policy_direction`(파이프 구분자를 `subject_alternatives=[["우천"],["실내 볼링장","볼링장","야외 피크닉"]]` **리스트의 리스트**로 바꿔 `split("|")` 제거)(25줄) ③ `ExpectedAuditSpec`+`audit_draft`+메타테스트(45줄).
  - idx7의 스키마/클라이언트 재선언은 `from langchain_lecture.workflow_lab import NoticeRequirements, step1_extract`(공용 모듈) 또는 최소한 **01강 이름을 그대로 유지**. `RAW_REQUEST` 변경은 주석으로 명시: `# ⚠️ 01강과 달리 문의번호 문장을 일부러 뺐습니다 (Case A 관찰용)`.
  - `model_copy` 1줄 팁: "Pydantic 객체 복사본을 만들며 일부 필드만 바꾸는 메서드(원본 불변)".

##### C-03. `04-05 → 04-06` (같은 27일차): 과정 최초의 비동기에서 부분 재시도까지 하루 만에

- **위치**
  - `notebooks/unit-04/05_python_async_for_llm.ipynb` 전체(개념 10개: `async def`, `await`, 코루틴 객체, 이벤트 루프, `gather`, `*(genexpr)` 언패킹, 최상위 `await`, `asyncio.run`, `get_running_loop`, `Semaphore`+`async with`).
  - `notebooks/unit-04/06_parallelization_and_partial_retry.ipynb idx3 code#2`(93줄, 워커 3개 복제), **`idx9 code#5`(114줄)**: L27-37 중첩 `async def tracked_*` **클로저**, L39-43 코루틴을 딕셔너리에 **미리 생성**, L47 `gather(*tasks.values(), return_exceptions=True)`, L53-59 `isinstance(res, Exception)`(L54), L65 `compute_backoff_delay(attempt=0)`, L69-73 `lambda` 재실행 팩토리, **`idx11 code#6`(112줄)**: L4 `dict[str, str] | list[str] | tuple[str, ...]` 유니온·Ellipsis 타입, L22 `all(...)`, 이후 회귀 테스트 4종 + **실제 6회 LLM 호출**까지 한 셀.
  - HTML `06-parallelization-and-partial-retry.html`: 93줄 워커 정의(idx3)와 `return_exceptions=False` 실험 코드(idx7)는 **웹에 미수록**(표 L85-104로만 대체).
- **왜 막히는가**
  - 클로저는 과정 A가 건너뛴 Track B에만 있었음 → `tracked_route`가 `call_counts`·`draft`를 어떻게 "기억"하는지 설명 0.
  - "코루틴은 생성 시점엔 실행되지 않는다"(05강 idx7에서 배움)와 "딕셔너리에 담는 순간 생성됨"(06강 L39)의 연결이 끊어져 있음. 왜 `lambda`가 필요한지(L64 주석) 이해하려면 이 둘을 동시에 붙잡아야 함.
  - "지수 백오프"를 소개하지만 재시도가 **딱 1회(attempt=0 고정)**라 "2배씩 커지는" 현상을 관찰할 수 없음.
  - Fail-Closed(`all([]) == True`)는 훌륭한 교훈이지만 112줄 셀 중간에 묻힘.
  - `04-05` Semaphore 실험(idx15)은 작업 4개 × 슬롯 4개라 **동시성 제한 효과가 전혀 보이지 않음**. 노트북 idx0 서술("2초·6초")과 코드(1초·3초)도 불일치.
- **완화 처방**
  1. **일정 재배치**: 04-05를 26일차 오후로 당기거나 04-06을 28일차 오전으로 미뤄 **비동기 기초와 실전 사이에 최소 하룻밤**을 둠(현재 03-04가 26일차 쌍).
  2. **04-05 보강 셀 2개**
     - (a) Semaphore 시각화: `asyncio.sleep` 기반 가짜 작업 8개 × `Semaphore(2)`로 `[t=0.0] 1,2 시작 → [t=1.0] 3,4 시작…` 타임스탬프 로그(15줄). LLM 비용 0.
     - (b) **"gather 중 하나가 터지면?" 예고 셀(8줄)**: 05강 끝에서 `mock_fail` 1개를 섞어 예외가 전파되는 것만 보여 주고 "해결은 다음 강의" → 06강 진입 장벽을 하루 전에 미리 낮춤.
  3. **클로저 다리 셀(04-06 idx8 앞, 12줄)**: `def make_counter(): n=0; def inc(): nonlocal n; n+=1; return n; return inc` → "안쪽 함수가 바깥 변수를 기억한다 = 클로저" 1분 데모. 06-08 md idx2의 클로저 설명을 **여기로 앞당김**.
  4. **idx9(114줄) 3단계 분해**
     - ① `compute_backoff_delay` + `for a in range(4): print(compute_backoff_delay(a))`로 0.15→0.3→0.6→1.2 **관찰**(10줄)
     - ② "1차 병렬 실행 + 성공/실패 분류"만(35줄): `tracked_*` 3개 대신 `make_tracked(name, worker_fn)` **팩토리 1개**로 축소
     - ③ "실패분만 재시도 + 호출 횟수 assert"(40줄)
  5. **idx3(93줄) 축소**: 3개 워커가 프롬프트 문자열만 다름 → `REVIEW_SPECS = {"route_time_check": "...", ...}` + `async def review(spec_id, draft, simulate_failure=False)` 1개 함수(~35줄). `simulate_failure`는 **래퍼(`with_fault(fn, fail=True)`)로 분리**해 "업무 코드 안에 시험 스위치를 넣지 않는다" 원칙도 함께 보여 줌.
  6. **idx11(112줄) 분해**: ① `aggregate_reviews` 정의(45줄) ② 실제 리포트 출력(10줄) ③ 회귀 단위 테스트 4종(30줄, LLM 미사용) ④ 영구 실패 실호출 시나리오(15줄, 선택 실행 표시). 유니온 타입 파라미터는 `unresolved_failures: dict[str, str]` **하나로 통일**(리스트·튜플 분기 제거).
  7. 웹 교재에 idx3(워커)·idx7(`return_exceptions=False` 실험) 코드 수록.

##### C-04. `04-08`: 3개 패턴 통합 부하 (+2.0)

- **위치**: `notebooks/unit-04/08_workers_execution_and_synthesis.ipynb idx3 code#2`(07강 스키마 재선언 + `plan_subtasks`를 **async·3튜플 반환으로 변경**, L35-48), `idx5 code#3`(71줄: `run_worker` + `synthesize_results`), `idx7 code#4`(55줄: 클램핑을 07강 `clamp_plan` 재사용 없이 **인라인 재구현** L13-15).
- **왜 막히는가**: 07강(동기, `plan_subtasks(goal) -> OrchestratorPlan`)과 같은 이름이 08강에서 `await plan_subtasks(goal) -> (plan, ms, (in, out))`로 바뀜. `clamp_plan`의 `audit_note`도 사라져 "07강에서 만든 건 버린 건가?" 혼란. 비동기(05·06) + 오케스트레이터(07) + 합성기(신규)를 동시에 머릿속에 올려야 함.
- **완화 처방**
  - 07강 끝에 **"동기 → 비동기 변환 미니 셀"**(10줄): 같은 `plan_subtasks`를 `async def`/`await async_client`로 바꾼 diff를 보여 주고 이름을 `plan_subtasks_async`로 구분.
  - 08강 idx7에서 `from 07강` 대신 공용 모듈의 `clamp_plan`을 **재사용**(`clamped = clamp_plan(plan, max_workers)` 1줄)해 "레고 조립" 서사를 살림.
  - 파이프라인 다이어그램(계획 → 클램프 → gather → 합성)에 **각 단계가 어느 강의 산출물인지 라벨**.

##### C-05. `04-10` idx3 (191줄): "같은 코드, 새 이름" 벽

- **위치**: `notebooks/unit-04/10_stopping_conditions_and_guardrails.ipynb idx3 code#2` — L12 `class EvalVerdict`(09강 `EvaluationResult`), L19 `_usage_counts`(4번째 사용량 헬퍼 이름), L26-29 `_contains_token`(09강과 동일), L33-60 `generate_copy`(09강 `generate_draft`), L63-104 `evaluate_copy`(09강 `evaluate_draft`) + **L97 `score=min(verdict.score, 60)`** + L99-102 중첩 삼항, L107-191 `run_guarded_optimizer`(파라미터 9개, 상태 변수 8개). HTML `10-stopping-conditions-and-guardrails.html` L44-234 전부 수록.
- **왜 막히는가**
  - 191줄 중 ~110줄이 09강의 **개명 복제**(`missing_items→failed_rules`, `specific_feedback→feedback`). 학생은 차이를 찾느라 진짜 신규인 "종료 사유 분기 4개"(L129-176, 특히 L130·L164)에 집중 못 함.
  - L97 클램프 때문에 모순 조건에선 점수가 항상 `≤60`으로 고정 → HTML L337 "50점→50점 정체 감지"는 **평가자 설계가 만든 인공 정체**. 학생은 "정체 감지 = 항상 잘 작동"으로 과일반화.
  - 토큰 예산은 반복 **시작 전**에만 검사(L130-132) → 926 > 900 초과(HTML L432)가 "소프트 예산"이라는 한계 미설명.
  - Fail-Fast `validate_constraints`(idx11)가 **맨 마지막**에 등장 — 논리상 루프 입구에 있어야 할 것.
- **완화 처방**
  1. **09강 이름 유지**(가장 저렴한 처방): `EvaluationResult`, `generate_draft`, `evaluate_draft`를 그대로 import/재사용하고 토큰 계측만 래퍼로 추가: `def with_usage(fn): ...`.
  2. idx3 → ① (선택) 09강 함수 토큰 계측 래퍼(25줄) ② `run_guarded_optimizer` **골격만**(`PASS`/`MAX_ITERS` 2조건, 40줄) ③ `NO_IMPROVEMENT` 추가 diff(10줄) ④ 토큰 예산 추가 diff(10줄). **조건을 하나씩 추가하는 점진적 노출**.
  3. `validate_constraints`를 ② 앞의 **0번 셀**로 이동 + 루프 함수 첫 줄에서 호출.
  4. "클램프와 정체 감지의 관계" 주의 박스: "이 실험의 정체는 평가자가 점수를 60으로 묶어서 생긴 것. 실제 서비스에선 점수가 ±5씩 흔들리므로 `score <= prev_score + tolerance` 같은 허용 오차가 필요".

##### C-06. `04-11 → 05-01/02`: 캡스톤 누락 + SDK 재전환

- **위치**: `apps/unit-04/01_workflow_inspector.py` L668-671(`selectbox` 옵션 3개: 체이닝·라우팅·평가자-최적화) / `notebooks/unit-04/11_streamlit_workflow_inspector.ipynb idx3`(`WorkflowStep`) vs 앱 L27 `StepRecord`(`status`, `meta` 추가) / idx9가 앱의 `s.status`, `s.meta`를 읽음 / `notebooks/unit-05/02_nodes_edges_first_graph.ipynb idx11`(`from langchain_openai import ChatOpenAI`).
- **왜 막히는가**: 04-05~08에서 가장 고생한 비동기 병렬·오케스트레이터가 인스펙터에 없어 **복습·통합 기회 상실**. 트레이스 모델이 노트북/앱 두 벌. Unit 05 들어서자마자 아무 설명 없이 LangChain 객체로 돌아감.
- **완화 처방**
  - 인스펙터 앱에 **4번째 패턴 "병렬 검토(부분 재시도)"** 추가(06강 `run_parallel_review_with_partial_retry`를 `asyncio.run`으로 감싸 Streamlit에서 호출 — Streamlit 내 비동기 실행 관용구까지 자연 학습).
  - 노트북 트레이스 모델을 **앱의 `StepRecord`로 통일**.
  - 05-02 idx10 md에 "Unit 04는 SDK 원시 호출로 패턴 뼈대를, Unit 05부터는 LangChain 객체를 노드 안에 넣는다(노드 = 아무 파이썬 함수)" 3줄 추가.


### 3-5. Unit 05 · LangGraph·CRAG (30일차~)

**요약**: 강의 13편 · 평균 **5.96** · 최고 8.5 (05-11) · S 2건 (05-07(+3.0), 05-09(+2.0)) · M 1건 (05-03(+1.5))

#### 3-5-1. 강의별 전수 표

| 강의 ID | 제목 | 체감 난이도 | 샤드 Δ | 정규화 Δ | 판정 | 최대 셀 / 총 코드 | 신규 개념 | 핵심 병목 요약 |
|---|---|---|---|---|---|---|---|---|
| **05-00** | Unit 05 인덱스(LangGraph란) | 3.0 | −2.5 | (인덱스) |  | — | 6 | U03/U04/U05 대응표(L55-105) 우수 |
| **05-01** | State와 TypedDict | 4.5 | +1.5 (−1.0) | −1.0 (vs 04-11) |  | 54 / 181 | 8 | `StateGraph` API 6종이 한 셀(idx7)에 동시 등장. "체크포인트·병렬 노드·stream_mode" 전방참조 |
| **05-02** | Node·Edge·compile | 4.0 | −0.5 | −0.5 |  | 58 / 186 | 6 | 원시 SDK → LangChain `ChatOpenAI`로 **SDK 재전환 무고지**, 01강 `NotRequired` 교훈과 달리 모든 키를 `""`로 채움 |
| **05-03** | 리듀서 덮어쓰기 vs 누적 | 5.5 | +1.5 | +1.5 | **M** | 53 / 203 | 6 | `Annotated` 메타데이터 마법(개념 절벽)이지만 **3요소 해부·TypeError 시연으로 잘 완화**. `make_logger` 클로저 무설명 |
| **05-04** | 조건부 간선 | 5.0 | −0.5 | −0.5 |  | 91 / 226 | 6 | 라우터(문자열) vs 노드(딕셔너리) 구분 설명 우수. U04-04의 결정론적 누락 계산이 canned 문자열로 **퇴행** |
| **05-05** | 순환·종료 제어 | 6.0 | +1.0 | +1.0 |  | **125** / 259 | 7 | idx5 125줄 한 셀. `check_length`와 `route_after_check`가 같은 조건을 **이중 판정**. U04-09/10 종료조건과의 대응 설명 없음 |
| **05-06** | MessagesState·add_messages | 4.5 | −1.5 | −1.5 |  | 49 / 180 | 6 | 휴지기. 설명 우수 |
| **05-07** | 체크포인터·HITL·타임 트래블 | **7.5** | **+3.0** | +3.0 | **S** | 85 / 248 | **13** | 도구 호출을 **Unit 08 예고 상태로 선사용**, `tools_condition`이 04강 "명시적 경로표" 원칙과 충돌, 거절(reject) 경로 미완 |
| **05-08** | RAG① Retriever 노드 | 4.5 | −3.0 | −3.0 |  | 50 / 168 | 5 | 친숙한 프레시마켓 데이터로 복귀. 실패 3유형 동기부여 탁월 |
| **05-09** | RAG② 대상·판본 판별 | 6.5 | +2.0 | +2.0 | **S** | 68 / 261 | 8 | 시행일 경계·ISO 문자열 사전순 비교 트릭·`AMBIGUOUS`·필터 생성기·9필드 State |
| **05-10** | RAG③ 근거 적합성 2단계 판정 | 7.5 | +1.0 (과부하) | +1.0 | Q 과부하 고원 | **158** / 382 | 7 | 09강 함수를 **더 읽기 어려운 중첩 삼항식으로 재작성**해 재선언, 158줄 셀, 14필드 State, 09강 필터를 **의도적으로 끔** |
| **05-11** | RAG④ 질의 재작성·재검색 | **8.5** | +1.0 (과부하) | +1.0 | Q 과부하 고원 | **242** / 456 | 7 | **단일 셀 242줄**·20필드 State·체인 4개 재선언. 리듀서 대신 수동 병합. 1차(k=2 무필터) vs 2차(k=5+필터) **교란 변수** |
| **05-12** | RAG⑤ 보류 노드·CRAG 완주 | **8.5** | 0 (과부하) | 0 | Q 과부하 고원(복붙 벽) | **270** / 482 | 6 | **과정 최대 셀 270줄**, 진짜 신규는 ~30줄. 보류 문자열에 메타데이터 혼입(06-05 계약과 충돌) |
| **05-13** | Streamlit 그래프 경로 앱 | 5.0 | −3.5 | −3.5 |  | 40 / 128 | 4 | 소비형 휴지기. 모듈 로딩 관용구가 04-11과 다름(`runpy` vs `importlib.util`) |

#### 3-5-2. 곡선 형태

01~06 완만 → **07 급등(+3.0)** → 08 급락(−3.0) → **09~12 4연속 상승(누적 +4.0)** → 13 급락(−3.5). 05-03 리듀서는 "잘 완화된 절벽"이지만, 그 리듀서를 05-11/12에서 버립니다.

#### 3-5-3. 절벽 해부 (원문 보존 · 출처: 샤드 2 §3 (C-01~C-18))

> 아래 블록은 샤드 원문입니다. 블록 안의 `§`·`C`·`처방 N` 번호는 해당 샤드의 내부 번호이고, 나머지 절은 부록 B에 있습니다.

##### C-07. `05-03`: `Annotated[list, operator.add]` 메타데이터 마법 (잘 완화된 절벽 — 칭찬 + 소폭 보강)

- **위치**: `notebooks/unit-05/03_reducers_overwrite_vs_append.ipynb idx4`(3요소 해부 md), `idx5 code#3 L8-9`, `idx7`(TypeError 시연), **`idx11 code#6 L11 make_logger`(클로저 팩토리, 무설명)**.
- **잘된 점**: "자료형 옆 포스트잇" 비유 + `operator.add(["a"], "b")` TypeError 재현은 모범적. LLM 호출 0으로 개념에 집중.
- **남은 병목**
  - "**누가·언제** 내 리듀서를 호출하나?"(제어 역전) — LangGraph가 `reducer(기존값, 노드반환값)`을 부른다는 호출 시점 그림이 없음.
  - **초기 입력도 리듀서를 통과**한다는 사실(초기 `visited_nodes=["x"]`를 넣으면 누적됨) 미언급 → 05-05 이후 매번 `[]`로 초기화하는 이유가 의식되지 않음.
  - **병렬 팬아웃에서 리듀서가 "필수"**(동시 쓰기 시 리듀서 없으면 `InvalidUpdateError`)라는 리듀서의 진짜 존재 이유가 Unit 05 전체에서 한 번도 시연되지 않음.
  - `make_logger`는 클로저(미학습).
- **처방**: ① 호출 타이밍 시퀀스 다이어그램(노드 반환 → 엔진이 `reducer(old,new)` 호출 → 새 상태) ② 6줄 실험 셀: 초기 입력 `["START"]`로 invoke해 결과에 포함됨을 보여 주기 ③ 선택 심화 셀: `START → (a, b 병렬) → END`에서 리듀서 없는 필드에 둘 다 쓰면 에러, `operator.add`면 성공(15줄) ④ `make_logger` 위에 "함수를 만들어 돌려주는 함수(클로저) — 04-06 다리 셀 참조" 주석.

##### C-08. `05-05` idx5 (125줄): 순환 그래프 한 셀 + 이중 판정

- **위치**: `notebooks/unit-05/05_loops_and_termination.ipynb idx5 code#3`(10필드 State L9-20, 프롬프트 2개 L23-42, 노드 3개 L45-92, 라우터 L96-101, 빌드 L104-125), `idx3 code#2 L16`(`RunnableConfig` 2번째 인자 자동 주입). HTML L45-169.
- **왜 막히는가**
  - `check_length`(L56-77)가 통과/상한/재작성 사유를 계산하고, `route_after_check`(L96-101)가 **같은 조건을 다시 계산** → "누가 결정하는가?" 혼란(두 진실의 원천).
  - 노드 함수에 `config: RunnableConfig`를 선언하면 엔진이 **알아서 넣어 준다**는 시그니처 마법을 그냥 사용.
  - 10키 초기 딕셔너리를 idx7·idx9·idx13에서 3번 손으로 타이핑.
  - Unit 04-09/10에서 배운 `PASS / MAX_ITERS / NO_IMPROVEMENT`와의 대응이 강의 본문에 없음(HTML에서 "04강" 언급은 05-04를 가리킬 뿐) — `NO_IMPROVEMENT`는 아예 빠짐.
- **처방**
  - idx5 → ① State + 프롬프트(35줄) ② 노드 3개(55줄) — `check_length`가 `next_action: Literal["done","rewrite","stop_max_retry"]`를 **상태에 기록**하고 라우터는 `return state["next_action"]` 1줄(05-04 "라우터는 읽기만" 원칙과도 일치) ③ 빌드+Mermaid(20줄).
  - `def make_init(**overrides) -> ReadingLoopState` 헬퍼로 초기 상태 3중 타이핑 제거.
  - **U04 ↔ U05 종료조건 대응표**(4행): `verdict.passed` ↔ `"done"`, `max_iters` ↔ `max_attempts` + `recursion_limit`, `stop_on_stagnation` ↔ (Unit 05엔 없음 → 실습 과제로 `prev_char_count` 필드 추가), `max_total_tokens` ↔ (미구현).
  - `RunnableConfig` 1줄 팁: "노드의 두 번째 매개변수 이름·타입이 `config: RunnableConfig`이면 LangGraph가 실행 설정을 자동 주입합니다(의존성 주입)."

##### C-09. `05-07` (+3.0): 체크포인터 + 아직 안 배운 도구 호출 + 타임 트래블

- **위치**: `notebooks/unit-05/07_checkpointer_and_threads.ipynb idx11 code#6`(85줄) — L4 `from langgraph.prebuilt import ToolNode, tools_condition`, L10-25 `@tool` 2개(`Literal` 인자 스키마), L29 `llm.bind_tools`, L41 `add_conditional_edges("chatbot", tools_condition)`, L46-49 `compile(checkpointer=..., interrupt_before=["tools"])`, L71 `pending_ai_msg.tool_calls`, L75 `stream(None, config)`. `idx13 code#7`(30줄): `get_state_history`, `next(s for s in ... if ...)`, `stream(None, to_replay.config)`. idx10 md가 "자세한 원리는 `Unit 08-01`"이라고 **전방참조**.
- **왜 막히는가**
  - 한 강의에 **3개 대주제**(①상태 영속·스레드 격리 ②정적 HITL ③타임 트래블)와 **도구 호출 속성 과정**이 겹침. `@tool`/`bind_tools`/`tool_calls`/`ToolMessage`/`ToolNode`는 Unit 08 내용.
  - `tools_condition`은 라우터와 경로표를 **숨기는 prebuilt** → 05-04에서 "경로표를 꼭 적어라"(HTML `04-conditional-edges.html` L186-190)와 정면 충돌.
  - 실험 셀(idx15) `APPROVE_DEPOSIT_TOOL=False`면 스레드가 **영원히 멈춘 채 방치** — "거절(reject)은 어떻게 하나?"(`update_state`로 `ToolMessage` 주입 등)가 없음 → HITL 멘탈모델이 "승인만 있는 HITL"로 굳음.
- **처방**
  1. **강의 2분할**: `05-07a 체크포인터·스레드·StateSnapshot`(현 idx1~9) / `05-07b 정적 중단·재개·타임 트래블`(현 idx10~15). 일정상 불가하면 최소한 idx10 앞에 **"도구 호출 3줄 요약 + 도구 없는 HITL 버전"**을 먼저.
  2. **도구 없는 HITL 워밍업 셀(20줄)**: 일반 노드 `draft_notice → send_notice`에 `interrupt_before=["send_notice"]` → `get_state().next == ('send_notice',)` → `stream(None, cfg)` 재개. **도구 개념 없이** 중단/재개 메커니즘만 먼저 체득.
  3. `tools_condition` 옆에 "내부적으로 하는 일" 5줄 직접 구현 라우터 병기: `def route(state): return "tools" if state["messages"][-1].tool_calls else END`.
  4. **거절 경로 셀(12줄)**: `graph.update_state(cfg, {"messages": [ToolMessage(content="사용자가 결제를 거절했습니다", tool_call_id=...)]}, as_node="tools")` 후 재개 → 챗봇이 거절을 안내. (Unit 08-13 Tier 2로의 다리도 강화)
  5. 타임 트래블의 `next(genexpr)` 위에 "조건에 맞는 첫 원소를 꺼내는 관용구" 1줄 주석.

##### C-10. `05-08 → 05-09` (+2.0): 장난감 그래프에서 비즈니스 규칙 판별기로

- **위치**: `notebooks/unit-05/09_target_resolution_and_metadata.ipynb idx6 code#3`(57줄, `resolve_target_version` 4분기 + 7개 단위 테스트), `idx8 code#4`(56줄, `QueryTarget` 5필드 + LCEL 체인 + 자연어 6건 하드 assert), `idx10 code#5`(68줄, 9필드 State + `build_chroma_filter` 4분기 + 2노드).
- **왜 막히는가**
  - `d < "2026-09-01"` 같은 **ISO 날짜 문자열 사전순 비교**(idx6 L20)는 "문자열을 부등호로 비교해도 되나?"라는 근본 의문을 남김(주석 1줄뿐).
  - `YYYY-MM-DD / YYYY-MM / YYYY` 3형식 × 명시판본 우선 × `AMBIGUOUS` = 도메인 규칙 자체가 복잡. 05-01~07의 장난감 상태(식단·독서)와 인지 거리가 큼.
- **잘된 점**: 순수 함수를 **LLM 없이 7개 단위 테스트로 먼저 검증**(idx6)하는 순서는 모범.
- **처방**
  - **진리표 워밍업(md 표 + 6줄 셀)**: `print("2026-08-31" < "2026-09-01", "2026-10" >= "2026-09", "2026" < "2026-09")` → 마지막이 `True`인 함정(길이가 다르면 사전순 비교가 직관과 어긋남)을 보여 주고 "그래서 형식별로 분기한다"로 연결. 이 한 셀이 `re.fullmatch` 3분기의 **존재 이유**를 설명.
  - idx10 `build_chroma_filter`를 독립 셀로 분리 + 4개 입력에 대한 출력 표(LLM 0).
  - 자연어 6건 assert는 `results` 표 출력 + **일치율(n/6)** 표시로 바꾸고, 불일치 시 경고만(아래 §6-3 참조).

##### C-11. `05-10` idx6 (158줄): 2단계 근거 판정을 거대 셀 하나에

- **위치**: `notebooks/unit-05/10_evidence_grading_node.ipynb idx4 code#2`(75줄: 09강 `resolve_target_version`을 **중첩 삼항식 `return (a,b) if cond else (c,d)`로 재작성**(L16-19) + `QueryTarget` 재정의(설명문이 09강과 다름) + `GradeDocument`/`EvidenceSufficiency` + 14필드 State), **`idx6 code#3`(158줄)**: L5-56 LCEL 체인 3개(긴 프롬프트 + 예시 내장), L59-69 `analyze_target`, **L70 `similarity_search(state["question"], k=2)` — 09강 필터를 의도적으로 끔**, L78-148 `grade_docs_node`(for-루프 + `if/elif/else` 메타데이터 가드 + 문단별 LLM + 로그 + 2단계 판정). `idx10`(58줄)에서 14키 상태 딕셔너리를 **두 번** 손으로 구성. HTML L69-226 수록, idx4는 미수록.
- **왜 막히는가**
  - 09강의 읽기 쉬운 `if/return` 버전을 **더 어려운 문법으로 재작성**해 재등장 → 같은 함수인데 다른 함수처럼 보임.
  - "방금 09강에서 필터를 배웠는데 왜 끄지?"의 이유가 L69 주석에만 존재.
  - 핵심 개념(문단은 관대하게·집합은 엄격하게)은 훌륭하지만 158줄이 그 개념을 가림.
- **처방**
  - `resolve_target_version`·`QueryTarget`은 **`src/langchain_lecture/crag_lab.py`로 승격**(rag_baseline처럼)해 `from langchain_lecture.crag_lab import resolve_target_version, QueryTarget`. 노트북엔 "09강에서 만든 함수를 모듈로 옮겼습니다" 1줄.
  - idx6 → ① 체인 3개(각각 `.invoke` 샘플 1회 포함, 50줄) ② `grade_one_doc(doc, state) -> (passed, reason, covered)` **순수 헬퍼 분리**(30줄) ③ `grade_docs_node`는 루프+2단계만(35줄) ④ 빌드(15줄).
  - 필터 OFF 이유를 md 박스로 승격: "**실험 설계 메모**: 판정기의 '거르는 힘'을 보려고 일부러 오염된 후보(k=2, 필터 없음)를 넣습니다. 실서비스는 09강 필터와 함께 씁니다."
  - idx10은 `make_state(question, **overrides)` 헬퍼 + "노드 함수를 직접 호출하는 단위 테스트 기법" 명명(좋은 기법인데 이름이 없음).

##### C-12. `05-11` idx8 (242줄) → `05-12` idx6 (270줄): 과정 최악의 복붙 벽

- **위치**
  - `notebooks/unit-05/11_query_rewrite_and_retry.ipynb idx6 code#3`(92줄: `resolve_target_version` **3번째 복제** + 스키마 3개 재선언 + `RewrittenQuery`/`rewriter_chain`), **`idx8 code#4`(242줄)**: L8-28 **20필드** `RetryRAGState`, L31-96 LCEL 체인 4개 재선언, L99-112 `retrieve_node`(1차 k=2 무필터 / 2차 k=5+필터), **L121 `prev_filtered = list(state.get("filtered_docs", []))`, L123 `logs = list(state.get("grade_logs", []))`** — 수동 누적, L154-160 `round_pages` 수동 append(L156), L215-242 라우터·빌드. HTML L215-456 수록.
  - `notebooks/unit-05/12_abstain_node_and_full_crag.ipynb idx4 code#2`(81줄: **4번째 복제** + `_doc_key` + 스키마 4개 + 21필드 `CRAGState`), **`idx6 code#3`(270줄)**: 전 CRAG 재선언. **진짜 신규는** L226-235 `abstain_response`(+`outcome`, L232 메타데이터 혼입 문자열), L198-223 `generate`의 결정론적 출처 덧붙이기·`AMBIGUOUS` 라벨 주입, L94-110 `retrieve`의 `AMBIGUOUS` 이중 검색(k=4+4) — **11강 대비 조용한 동작 변경**이 270줄에 매몰. 노드 이름도 `analyze_target_node → analyze_target`으로 바뀜. L246-255 `for name, fn in [...]: builder.add_node(name, fn)` 관용구 신규. HTML L51-320 수록.
- **왜 막히는가**
  - 학생이 "11강과 12강의 차이"를 찾으려면 **512줄을 눈으로 diff**해야 함. 신규 개념(보류 노드)은 단순한데 체감 난이도는 과정 최고.
  - 05-03에서 배운 커스텀 리듀서(`append_unique`)로 `filtered_docs: Annotated[List[Document], merge_unique_docs]`, `grade_logs: Annotated[list, operator.add]`를 쓰면 될 일을 수동 병합 → **"리듀서는 시험용이고 실전에선 안 쓰나?"**라는 잘못된 교훈.
  - 11강 1차/2차 검색이 **k와 필터를 동시에 바꿈** → 2차 성공이 "질의 재작성" 덕인지 "필터+k=5" 덕인지 분리 불가(교란 변수). Unit 06-08의 단일 변수 원칙과 모순.
  - 정확한 방문 경로 리스트(11강 idx10, 12강 idx8)·답변 부분문자열 하드 assert → LLM 흔들림 시 이후 셀 전부 정지.
- **처방 (가장 효과 큰 구조 개편)**
  1. **`src/langchain_lecture/crag_lab.py` 신설(읽기 전용 감사 관점의 권고)**: `resolve_target_version`, `QueryTarget`, `GradeDocument`, `EvidenceSufficiency`, `RewrittenQuery`, `_doc_key`, `merge_unique_docs`, `make_chains(llm)`, `make_init_state()`를 모듈화. 09~12강·06-07·앱이 **같은 함수를 import**.
  2. **강의별 "증분(diff) 셀" 원칙**: 각 강의는 "지난 강의 그래프 + 이번에 바뀌는 노드/엣지"만 노출.
     - 11강 핵심 셀 예시(~60줄): `rewrite_query_node`(15줄) + 수정된 `retrieve_node`(15줄) + `route_after_grade`(8줄) + 빌더에 `add_edge("rewrite_query","retrieve")` 추가(10줄).
     - 12강 핵심 셀 예시(~45줄): `abstain_response`(12줄) + 라우터에 3번째 분기 추가(diff 강조) + `generate` 출처 덧붙이기 변경점만.
  3. **리듀서 재사용으로 05-03 회수**: `filtered_docs: Annotated[List[Document], merge_unique_docs]`, `grade_logs: Annotated[List[dict], operator.add]`, `round_pages: Annotated[List[dict], operator.add]` → `grade_docs_node`가 `{"filtered_docs": round_passed}`만 반환. md에 "**03강 리듀서가 여기서 쓰입니다!**" 콜백 박스.
  4. **교란 제거 실험 셀(ablation, 20줄)**: (a) 2차에 원 질문 그대로+필터+k=5 (b) 재작성 질의+무필터+k=2 (c) 재작성+필터+k=5 — 각 경우 3쪽 회수 여부 표. "재작성 기여"를 숫자로 보여 주면 Unit 06-08 단일 변수 원칙과도 연결.
  5. 12강 상단에 **"11강 → 12강 변경점 4가지" 체크리스트 md**(보류 노드 / outcome 필드 / AMBIGUOUS 이중 검색 / 결정론적 출처 표기).


### 3-6. Unit 06 · LLMOps·평가·게이트 (~42일차)

**요약**: 강의 10편 · 평균 **6.90** · 최고 8.5 (06-05) · S 2건 (06-05(+3.0), 06-07(+2.0)) · M 2건 (06-01(+1.5), 06-03(+1.5))

#### 3-6-1. 강의별 전수 표

| 강의 ID | 제목 | 체감 난이도 | 샤드 Δ | 정규화 Δ | 판정 | 최대 셀 / 총 코드 | 신규 개념 | 핵심 병목 요약 |
|---|---|---|---|---|---|---|---|---|
| **06-00** | Unit 06 인덱스(LLMOps 입문) | 3.5 | −1.5 | (인덱스) |  | — | 7 | 5대 개념표 우수 |
| **06-01** | LangSmith 추적 기초 | 6.5 | **+3.0** (+1.5) | +1.5 (vs 05-13) | **M** | 75 / 278 | **12** | 새 플랫폼·새 어휘·비동기 조회·DSL 첫 등장·숨은 폴백. `time.sleep` 안티패턴 |
| **06-02** | 태그·메타데이터·필터링 | 6.5 | 0 | 0 |  | 52 / 289 | 9 | 기록 채널 4종 선택 과부하, 전위 표기 DSL, pandas 마스크 |
| **06-03** | 실패 Trace A vs B 진단 | **8.0** | +1.5 | +1.5 | **M** | **230** / 512 | 9 | **선수 역전**(05강 평가기 선사용), 230줄 셀, 고장 주입형 프롬프트, `fixed` 프롬프트의 정답 하드코딩 |
| **06-04** | 골든 데이터셋 설계 | 5.5 | −2.5 | −2.5 |  | 75 / 225 | 8 | 휴지기(LLM 없음). 고급 pandas `agg`·멱등 upsert 75줄 |
| **06-05** | 결정론적 코드 평가자 | **8.5** | **+3.0** | +3.0 | **S** | **140** / 435 | **11** | **과정 최대 정규식 절벽**(9줄 중첩 정규식+pos 스캐너), 140줄 인용 파서 — **웹 교재에 둘 다 없음** |
| **06-06** | LLM-as-a-Judge 근거성 | 5.5 | −3.0 | −3.0 |  | 78 / 224 | 7 | 개념 명확. 심사관 판정 6건 하드 assert |
| **06-07** | 기준선 LCEL vs CRAG | 7.5 | +2.0 | +2.0 | **S** | **274** / 504 | 8 | 274줄 "Unit 05 CRAG"는 실제 Unit 05와 다른 그래프, 웹 미수록, `evaluate()` 결과 구조 무설명 |
| **06-08** | 단일 변수 통제 실험 | 6.5 | −1.0 | −1.0 |  | 61 / 232 | 7 | **클로저 첫 정식 설명**(너무 늦음). n=8 통계 노이즈·p95 미계산 |
| **06-09** | SHIP/HOLD 게이트·VETO | 7.0 | +0.5 (과부하) | +0.5 |  | 63 / 229 | 8 | 핵심 게이트 알고리즘 **은닉**, 날짜 판별이 05-09 `AMBIGUOUS` 규칙과 **모순**(`"2026" in q → v2.0`) |
| **06-10** | 회귀 등록·3단계 게이트 | 7.5 | +0.5 (과부하) | +0.5 |  | 71 / 280 | 7 | 블랙박스 게이트 5종, 26개 이름 import 벽, REG01 해결책 **사전 내장(서사 누수)** |

#### 3-6-2. 곡선 형태

**6.5 이상이 7강 연속인 고원**이고 봉우리는 06-03(8.0)과 06-05(8.5)입니다. 휴지기는 06-04·06-06뿐이라 인지 피로가 가장 많이 쌓이는 단원입니다. 06-10 → Unit 12 Part 1(43일차) 링크가 없습니다(§4-C).

#### 3-6-3. 절벽 해부 (원문 보존 · 출처: 샤드 2 §3 (C-01~C-18))

> 아래 블록은 샤드 원문입니다. 블록 안의 `§`·`C`·`처방 N` 번호는 해당 샤드의 내부 번호이고, 나머지 절은 부록 B에 있습니다.

##### C-13. `05-13 → 06-01` (+1.5, 인덱스 대비 +3.0): 새 플랫폼 + 숨겨진 폴백

- **위치**: `notebooks/unit-06/01_langsmith_setup_and_first_trace.ipynb idx1 code#1`(`configure_langsmith_session`), `idx5 code#3`(75줄, 중첩 `@traceable` + `langsmith_extra`), `idx9`(`ls.tracing_context` + `ls.trace` + `rt.end`), **`idx11 code#6 L26` / `idx15 code#8 L32` `time.sleep(1.5)`**, 06-02 idx9 L24, 06-03 idx11 L78. `src/langchain_lecture/eval_utils.py` L690-736(`configure_langsmith_session`), L705 `_install_local_trace_hooks_once`, **L731/L734 `_ls_ctx._GLOBAL_TRACING_ENABLED` 조작**, L230 `_match_prefix_filter`(자체 DSL 파서), L739-790 `resolve_trace_batch_tag`(prefix로 **과거 실행 태그**를 찾아 반환할 수 있음). HTML `01-langsmith-setup-and-first-trace.html` L89: "세부 세션 안전장치는 … 깔끔하게 캡슐화".
- **왜 막히는가**
  - 신규 개념 12개: Project/Trace/Run/Span/Root/Child, `run_type`, `langsmith_extra`(함수 시그니처에 없는 **마법 키워드 인자**), `tracing_context`, `trace` 컨텍스트, `runs.query`의 7개 파라미터, `has(tags,"…")` DSL, 폴링, `parent_run_ids` 깊이.
  - 무료 한도(429) 초과 시 학생 화면의 표·트리는 **로컬 에뮬레이션** 결과인데 LangSmith 웹 UI는 비어 있음 → "노트북은 되는데 대시보드엔 없다" 미스터리. `resolve_trace_batch_tag`의 폴백은 **이전 실행의 태그**를 돌려줄 수도 있어 "방금 실행 결과"라는 보장이 깨짐.
  - 04-05에서 "async 안 `time.sleep` 금지"를 배웠는데 여기선 그대로 사용 → 모순된 신호.
- **처방**
  1. **모드 고지 1줄**: `configure_langsmith_session` 반환 직후 `print("추적 모드:", "☁️ LangSmith 클라우드" if is_langsmith_ingest_active() else "💻 로컬 수집기(무료 한도 초과 시 대체) — 웹 대시보드에는 보이지 않습니다")`. HTML에 같은 내용의 주의 박스.
  2. `time.sleep(1.5)` → `await asyncio.sleep(1.5)`(4곳) + 1줄 주석 "04-05에서 배운 대로, await 루프 안에서는 asyncio.sleep".
  3. **06-01 분할 노출**: ① `@traceable` 단일 + 웹 UI 스크린샷(조회 코드 없이) ② 중첩 트리 ③ `langsmith_extra`·`ls.trace`(선택) ④ 마지막에 `runs.query` — "UI에서 본 것을 코드로 다시 읽기". 현재는 조회 API가 개념 이해보다 먼저 무게를 차지.
  4. 폴링 루프를 `async def wait_for_roots(tag, n, timeout=15)` 헬퍼 1개로 감싸 06-01/02/03이 공유(각 강의 15줄 절감).

##### C-14. `06-02`: 전위 표기 필터 DSL + 기록 채널 4종

- **위치**: `notebooks/unit-06/02_tags_metadata_and_filtering.ipynb idx8`(DSL 5줄 치트시트), `idx9 code#5`(L27-46 `and(has(tags, "{query_tag}"), and(eq(metadata_key, "product_model"), eq(metadata_value, "P100")))`), `idx11`(`r.metadata or (r.extra or {}).get("metadata", {})`), `idx13`(pandas `&`/`|` 마스크).
- **왜 막히는가**: f-string 안에 따옴표로 감싼 DSL 안에 또 따옴표(`"{query_tag}"`) — 3중 인용 구조. `metadata_key`/`metadata_value` 쌍 표기는 직관적이지 않음. 기록 채널이 LCEL `config` / `get_current_run_tree` / `tracing_context` / (06-01의) `langsmith_extra` 4종인데 "언제 무엇을"의 결정 규칙이 tags vs metadata 표뿐.
- **처방**: ① DSL 조립 헬퍼 2개(`has_tag(t)`, `meta_eq(k,v)`, `AND(*xs)`)를 먼저 보여 주고 출력 문자열을 print → **문자열을 손으로 쓰기 전에 구조를 눈으로** ② "기록 채널 선택표"(정적 라벨→LCEL config / 실행 중 계산값→`get_current_run_tree` / 블록 공통→`tracing_context` / 호출 1회 이름 변경→`langsmith_extra`) ③ `r.metadata or (r.extra or {}).get(...)`에 "SDK 버전에 따라 메타데이터 위치가 달라 방어적으로 읽음" 주석.

##### C-15. `06-03` idx5 (230줄): 선수 역전 + 고장 주입 + 평가 누수

- **위치**: `notebooks/unit-06/03_failure_trace_a_vs_b_diagnosis.ipynb idx1 code#1 L15`("05강에서 직접 구현할 … 미리 불러와"), HTML `03-failure-trace-a-vs-b-diagnosis.html` L40 동일 서술. **`idx5 code#3`(230줄)**: L2-51 `retrieve_chunks`(3모드, `seen_ids` 중첩 루프), L55-101 `generate_answer`(3모드, 장문 프롬프트 3개, L62 고장 주입 분기) — **`generation_misread` 모드 프롬프트: "첫 번째 문단만 읽고 … 뒤쪽 문단은 읽지 마세요"**, **L81 `fixed` 프롬프트: "'보냉백' 지원 여부(1쪽 요약표)와 … '1년'(2쪽 본문) … 해동 … 제외(3쪽) … 1,2쪽/2,3쪽을 표기"**, L104-153 `diagnose_answer_against_evidence`(8파라미터, 튜플 집합 차집합), L157-205 `run_diagnosis_case`(9파라미터, `**diag` 언패킹), L209-230 메타테스트. `idx11`(100줄). HTML L122-351 수록. HTML L586-589는 "P100 하드코딩 금지" 경고.
- **왜 막히는가**
  - `validate_citations`/`evaluate_keywords`의 **4요소 인용 계약 규칙을 아직 모르는 상태**에서 그 결과로 원인을 분류 → 판정 근거가 블랙박스.
  - 생성 오독(B형)이 **"읽지 마세요"라는 고장 주입 지시**로 만들어졌다는 사실이 "통제된 진단 픽스처"라는 표현에만 숨어 있어, 학생이 "LLM이 원래 이렇게 오독한다"로 일반화할 위험.
  - `fixed`가 성공하는 이유의 상당 부분이 **문항별 정답 위치를 프롬프트에 박아 넣은 것** — 바로 아래 경고("하드코딩 금지")와 정면 모순. 학생은 "평가셋에 맞춰 프롬프트를 쓰는 것"을 정답으로 학습.
- **처방**
  1. **순서 교정**: 06-05(코드 평가자)를 06-03 앞으로, 또는 06-03 앞에 "4요소 인용 계약 1페이지 요약 + `validate_citations` 입·출력 예 3개" 미니 섹션(코드 내부는 05강에서) 삽입.
  2. 고장 주입을 **명시적 라벨**로: `mode="generation_misread"` → `mode="injected_misread"` + 프롬프트 위 주석 `# ⚠️ 실습용 고장 주입: 일부러 앞 문단만 읽게 만든 취약 프롬프트입니다`.
  3. `fixed` 프롬프트를 **일반 원칙형**으로: "원칙 조항과 그 다음 쪽의 예외 조항이 함께 있으면 둘 다 서술하고, 실제 사용한 모든 문단의 쪽수를 표기하라" — 문항별 쪽수·키워드 제거. 그 대신 B200_SPEC 교차검증(idx13)을 **본 실험**으로 승격해 일반화를 증명.
  4. idx5 → ① `retrieve_chunks`(30줄) ② `generate_answer`(프롬프트를 상단 상수 `PROMPTS = {...}`로 분리 후 15줄) ③ `diagnose_answer_against_evidence`(순수 함수, LLM 없이 단위 테스트 3개 포함, 50줄) ④ `run_diagnosis_case` 오케스트레이션(30줄). `run_diagnosis_case`는 9개 인자 대신 **`spec: dict` 1개**(`Q04_SPEC`을 그대로 전달).

##### C-16. `06-05` idx3 (111줄) · idx7 (140줄): 과정 최대 정규식 절벽 (웹 교재 미수록)

- **위치**: `notebooks/unit-06/05_rule_based_evaluators.ipynb idx3 code#2` — L17-27 `_CANONICAL_ABSTAIN_SENTENCE_RE`(중첩 `(?:…)` 그룹·조사 선택 `(?:을|를|이|가|은|는)?`·대안 분기·`[.!]?`), L28-32 문의 안내 정규식, L41-70 `validate_canonical_abstention`(**`compiled.match(text, pos)` + `m.end()` 수동 스캐너 while 루프**), L80-111 `check_abstention_contract`(6분기, `explicit_abstained` True/False/None 3상태). **`idx7 code#4`(140줄)** — L2-7 `DOC_SPECS`, L9-13 정규식 5개, L16-47 `_parse_page_field`(범위/단일 파싱·오류 6종), L50-77 `parse_citations`(`re.findall(r"\[([^\]]+)\]")` + 7키 오류 딕셔너리 리터럴을 **5번 반복**), L80-140 `citation_accuracy`(조기 반환 규칙 7개). HTML `05-rule-based-evaluators.html`은 Cell 6/10/12/14/16만 수록 → **idx3·idx7 웹 미수록**.
- **왜 막히는가**
  - 정규식 학습 경로: Unit 01 `\d+` → Unit 04 lookaround → **곧바로 한국어 문장 문법을 기술하는 9줄 정규식**. 중간 단계(비캡처 그룹, 선택 그룹, `fullmatch` vs `match(pos)`)가 없음.
  - "화이트리스트 = 허용 문장을 다 벗겨 내고 남은 게 0글자여야 통과"라는 **알고리즘 아이디어**는 단순한데, 정규식 리터럴이 아이디어를 가림.
  - 7키 오류 딕셔너리 반복이 실제 로직(4필드 계약)보다 더 많은 화면을 차지.
  - 웹으로 예습한 학생은 이 코드를 **처음 노트북에서** 봄.
- **처방 (단계별 노출 vs 캡슐화 조정안)**
  - **원칙**: 06-05의 학습 목표는 "평가자 시그니처 `(run, example) -> {key, score, comment}`와 반례 주도 설계"이지 "한국어 정규식 작성"이 아님 → **정규식 엔진은 캡슐화, 알고리즘은 노출**.
  - **① 개념 셀(신규, 15줄)**: 정규식 없이 화이트리스트를 문자열 목록으로 구현: `ALLOWED = ["제공된 문서에서 확인할 수 없어 답변을 보류합니다.", "자세한 사항은 고객행복센터로 문의해 주세요."]; rest = answer; for s in ALLOWED: rest = rest.replace(s, ""); return rest.strip() == ""` → 반례 3개 통과/실패 확인. **아이디어를 5분 만에**.
  - **② 다리 셀(15줄)**: "어미·조사 변형까지 허용하려면?" → 정규식 미니 문법 3개만: `(?:A|B)`(묶음+택일), `X?`(있어도 되고 없어도 됨), `\s*`(공백 0개 이상). `re.fullmatch(r"답변을?\s*보류(?:합니다|하겠습니다)\.?", s)` 4개 입력 테스트.
  - **③ 실전**: 9줄 정규식은 `from langchain_lecture.eval_utils import validate_canonical_abstention`로 **가져다 쓰고**, "펼쳐 보기"(심화) 셀에 원문 + 줄별 주석 표(각 줄이 허용하는 표현 예시).
  - **`parse_citations` 축소**: `def _bad(raw, err, **partial): return {"raw": f"[{raw}]", "valid": False, "error": err, "source": None, "model": None, "version": None, "pages": [], **partial}` 헬퍼로 5회 반복 제거(140줄 → ~95줄). `citation_accuracy`의 7개 규칙을 md 표(규칙 → 반례 → 점수)로 먼저 보여 주고 코드는 표 순서대로.
  - 웹 교재에 최소한 ①②와 화이트리스트 알고리즘 설명, `citation_accuracy` 규칙 표 수록.

##### C-17. `06-07` idx7 (274줄): "Unit 05 CRAG"라는 이름의 다른 그래프

- **위치**: `notebooks/unit-06/07_baseline_lcel_vs_langgraph.ipynb idx1 code#1`(65줄 중 import ~30줄), **`idx7 code#4`(274줄)**: L2-18 `resolve_target_version`(**6번째 복제**, 또 다른 축약 스타일), L19-60 스키마 4개 + 22필드 State(신규 `abstain_metadata`), **L78 `def build_unit05_crag_graph(vs, model)`** 내부 클로저 노드들, L227-231 `g.add_node` 5개(**`analyze_target` 노드 없음**). idx0 md: "5개 노드", "1차 k=2 → 필터 재검색 k=4". HTML은 Cell 4/10/12/14/16만 수록 → **274줄 미수록**. `idx13`: `item["evaluation_results"]["results"]` 구조 무설명.
- **왜 막히는가**: 05-12에서 학생이 만든 것은 6노드·k=5·`AMBIGUOUS` 4+4 이중 검색·문자열 내 메타데이터 보류. 06-07 기준선은 이와 다른데 "Unit 05 CRAG"라 부름 → 지표 차이를 자기 코드와 연결할 수 없음. 05-12 보류 문자열(`(재검색 1회 수행 / 재작성 검색어: …)`, `05-12 idx6 L232`)은 06-05 화이트리스트 계약을 **통과하지 못하므로** Unit 06이 몰래 고친 것인데, 그 이유가 06-05 md 한 문단에만 있음.
- **처방**
  - 명칭 교정: "Unit 05 CRAG **(평가용 개정판 v2)**" + 변경 4가지 표(analyze_target 통합 방식 / k 설정 / `abstain_metadata` 분리 이유 / 보류 문구 표준화).
  - 그래프 본체는 `crag_lab.build_crag_graph(vs, llm, variant="eval_v2")`로 import → 노트북엔 "타깃 래퍼"(25줄)만.
  - **Unit 05-12에 미리 다리 놓기**: 05-12 `abstain_response`에 "Unit 06에서 이 보류 문자열을 자동 채점할 때 메타데이터가 섞이면 실패합니다 — `abstain_metadata`로 분리하는 개선은 06-05/07에서" 예고 주석.
  - `ExperimentResults` 구조 미니 셀(8줄): `first = next(iter(res_lcel)); print(first.keys()); print(first["evaluation_results"]["results"][0])`.

##### C-18. `06-09`/`06-10`: 핵심 게이트 은닉 + 개념 퇴행 + 서사 누수

- **위치**
  - `notebooks/unit-06/09_ship_hold_decision_gate.ipynb idx1 code#1`(import 26개 중 게이트 함수 다수), `idx11 code#6`에서 `evaluate_dev_gate` 호출만. 실체는 `src/langchain_lecture/eval_utils.py` L1711-1805(~95줄: 완전성 검증 → 문항×지표 회귀 → VETO(근거성 회귀 1건 또는 핵심 문항 인용 회귀) → 원시 수치 예산 → 평균). 반환 딕셔너리 키가 한국어(`"Dev 조건부 판정"`) + `_passed` 비공개 키 관례.
  - **`06-09 idx5 code#3 L31` / `06-10 idx3 code#2 L28`: `asks_v2 = (...) or ("2026" in q)`** → "2026년에 주문"이 v2.0으로 라우팅 = **05-09의 `AMBIGUOUS` 규칙과 정면 모순**.
  - **`06-09 idx5 L11`(PROMPT_SHIP)**: "'도서·산간' 지역의 '종이 보냉박스' 전환 … 원문 용어를 포함" — 그러나 **dev 8문항 어디에도 '도서'가 없음**(골든셋 JSON 확인). 이 내용은 **06-10에서 "운영 중 새로 발견"되는 REG01**(`06-10 idx7 L13 must_include ["도서·산간","종이 보냉박스"]`)의 해결책 → 미래 사건의 해답이 과거 프롬프트에 이미 존재.
  - `06-10` 게이트 5종(`evaluate_regression_gate`, `build_regression_gate_report`, `evaluate_holdout_gate`, `build_final_release_summary_table`(12 kwargs), `evaluate_final_release_gate`) 전부 블랙박스. `build_candidate`·`PROMPT_*`는 06-09에서 **복붙**.
- **왜 막히는가**
  - 06-05에선 평가자를 손으로 만들게 했는데, Unit 06의 **클라이맥스 개념(SHIP/HOLD·VETO)**은 `import`로 끝 → "게이트가 실제로 무슨 순서로 판단하는지" 학생이 재현 불가. 결과 문자열만 읽게 됨.
  - 날짜 판별 퇴행은 Unit 05 학습을 **무효화하는 신호**.
  - REG01 서사 누수는 "회귀 루프"의 핵심 교훈(발견 → 등록 → **수리** → 재검증)에서 **수리 단계가 이미 끝나 있는** 모순. 학생은 "회귀 문항은 원래 통과하는 것"으로 오해.
  - n=8×4지표의 "단 1셀 회귀 → HOLD" 규칙은 LLM 심사관 노이즈만으로도 HOLD가 날 수 있는데 반복 실행·허용 오차 논의가 없음.
- **처방**
  1. **게이트를 노트북에서 직접 구현(30~40줄 축약판)**: `def mini_gate(base, cand): (1) 누락 검사 → (2) for qid, m: 근거성 하락 시 VETO → (3) 예산 → (4) 평균` + 합성 행 3종(이미 있는 `_make_sample_dev_rows`)으로 단위 테스트 → 그다음 "실무용 강화판은 `eval_utils.evaluate_dev_gate`(경계값·NaN 방어 추가)" 소개. 06-05와 같은 "직접 만들고 → 공용 모듈과 일치 확인" 패턴으로 통일.
  2. `build_candidate`의 키워드 판별을 **05-09 `resolve_target_version` 재사용**으로 교체(`AMBIGUOUS`면 필터 없음). 이것만으로 Unit 05 ↔ Unit 06 연속성 회복.
  3. **REG01 서사 복원**: 06-09 `PROMPT_SHIP`에서 '도서·산간/종이 보냉박스' 문구 삭제 → 06-10에서 ① 기존 `cand_ship`로 REG01 실패 재현 ② **프롬프트에 원칙형 지시 추가한 `cand_ship_v2`** ③ dev+REG01 9문항 재평가 ④ holdout 1회 — 진짜 "발견→수리→회귀 통과" 루프.
  4. 게이트 민감도 미니 실험(선택, 비용 경고): 같은 후보를 2회 평가해 **문항별 점수 변동표** → "이 정도 노이즈가 있으니 VETO 규칙은 반복 평가 또는 tolerance와 함께"라는 실무 감각.
  5. 06-10 import 26개를 `from langchain_lecture import eval_utils as ev` 1줄 + `ev.evaluate_dev_gate(...)` 표기로 → "import 벽" 해소.

---


### 3-7. Unit 07 · PostgreSQL·트랜잭션·비동기 풀 (53~55일차 · 24h)

**요약**: 강의 6편 · 평균 **6.42** · 최고 8.5 (07-06) · S 0건  · M 3건 (07-03(+1.5), 07-05(+1.5), 07-06(+1.5))

#### 3-7-1. 강의별 전수 표

| 강의 ID | 제목 | 체감 난이도 | 샤드 Δ | 정규화 Δ | 판정 | 최대 셀 / 총 코드 | 신규 개념 | 핵심 병목 요약 |
|---|---|---|---|---|---|---|---|---|
| **07-00** | 단원 도입: 왜 에이전트에 관계형 DB와 트랜잭션이 필요할까? | 3.0 | — | (인덱스) |  | 22 (미리보기) / 22 | 4 | 동기 부여는 우수하다. 미리보기 코드에 `async with` · `yield`가 섞여 있어 첫 페이지부터 겁을 줄 수 있음 |
| **07-01** | PostgreSQL 연결과 관계형 스키마(PK · FK · CHECK) 설계 | 6.0 | **+1.0** (도메인 전환) | −1.5 (vs 06-10) | Q 도메인 전환 | 68 (nb c3) / 213 | 18 | 첫 SQL인데 `conn.transaction()` · `%s` · `RETURNING` · `JOIN` · `GROUP BY` · `CASE`를 미리 당겨 씀. 부분 고유 인덱스는 이름만 확인함 |
| **07-02** | SELECT · WHERE · 정렬 · NUMERIC · NULL | 5.0 | −1.0 | −1.0 |  | 51 (nb c3) / 193 | 14 | `::FLOAT8` 캐스팅 · `ANY(%s)` · `(%s OR ...)` 토글 트릭을 바인딩(04강)보다 먼저 사용 |
| **07-03** | JOIN과 GROUP BY · HAVING | 6.5 | **+1.5** 🔶 | +1.5 | **M** | 49 (nb c7) / 239 | 13 | LEFT JOIN 함정 2종 + HAVING + CTE 3중 집계. Fan-out은 설명만. HTML에 ON/WHERE 실험이 빠짐 |
| **07-04** | DML 파라미터 바인딩과 SQL 인젝션 | 5.5 | −1.0 | −1.0 |  | 50 (nb c7) / 180 | 12 | `sql.Identifier` + 화이트리스트 + 클로저 함수. 트랜잭션 블록을 05강보다 먼저 사용 |
| **07-05** | 트랜잭션 원자성(COMMIT · ROLLBACK) | 7.0 | **+1.5** 🔶 | +1.5 | **M** | 43 (nb c9) / 198 | 17 | ACID · SAVEPOINT · 격리 수준 · FOR UPDATE · 데드락 · 두 세션 데모. 동시성은 실제로 재현하지 않음 |
| **07-06** | 비동기 커넥션 풀과 `@asynccontextmanager` | **8.5** | **+1.5** 🔴 (질적 전환) | +1.5 | **M** · Q 질적 전환(yield·async) | **83** (nb c7) / 232 | 18 | 처음 보는 `yield` · `nonlocal` · `create_task` · `gather` · 풀 수명주기. 6단 들여쓰기 |

#### 3-7-2. 곡선 형태

6.0 → 5.0 → 6.5 → 5.5 → 7.0 → **8.5**. 톱니형 끝에서 **질적 절벽**(SQL 의미론 → 파이썬 실행 모델)이 옵니다. Part A 66개 노트북에 `yield`는 0회입니다.

#### 3-7-3. 절벽 해부 (원문 보존 · 출처: 샤드 3 §4 (4-1~4-11))

> 아래 블록은 샤드 원문입니다. 블록 안의 `§`·`C`·`처방 N` 번호는 해당 샤드의 내부 번호이고, 나머지 절은 부록 C에 있습니다.

#### 4. 난이도 급등 · 인지 과부하 상세 분석 (절벽별)

> 각 절벽마다 **① 위치(파일 · 줄 · 셀) ② 학습자가 막히는 지점(근본 원인) ③ 완화 처방(실행 가능한 단위)** 순서로 적는다.

##### 4-1. 🟡 07-01 — 첫 강의부터 미리 당겨 쓴 문법 6종 + 부분 고유 인덱스의 "이름만 존재"

**① 위치**

| 문제 | 위치 |
| :--- | :--- |
| DDL 데모 셀에 `information_schema` + `GROUP BY` + `ORDER BY CASE ... END` + `JOIN` + `pg_indexes` 조회까지 포함 | `notebooks/unit-07/01_postgres_setup_and_relational_schema.ipynb` nb c3 (68줄), html `In "Cell 4"` L133-L202 |
| 무결성 실험마다 `with conn.transaction():` (07-05 내용) + `%s` 바인딩 (07-04 내용) | nb c5 · c7 · c11, html L224 · L276 |
| 실습 셀에서 `RETURNING`(07-04) + `raise RuntimeError("LAB_DRY_RUN_ROLLBACK")`로 롤백하는 드라이런(07-05 개념) | nb c11 |
| 부분 고유 인덱스: 표(html L124-127)와 마크다운(nb c2)에서 "원천 차단"이라고 설명하지만, **DDL 원문은 노트북 어디에도 없고**(`post_mid_db.py:96-103`에만 있음) **위반 실험도 없다.** Unit 07 · 08 전체 노트북에서 이 인덱스는 `pg_indexes` 이름 조회 1회가 전부이고, 실제 위반 장면은 Unit 11-04에서야 나온다 | nb c3 마지막 `SELECT indexname ...` |

**② 근본 원인**: 비전공자에게 07-01은 **SQL이라는 새 언어의 첫 시간**이다. 그런데 한 셀 안에서 "구조를 정의하는 SQL"과 "카탈로그를 조회·집계하는 SQL"이 섞인다. 학습자는 `CASE table_name WHEN 'customers' THEN 1 ...`이나 `GROUP BY`가 왜 거기 있는지 알 수 없어 **핵심(PK · FK · CHECK)에서 주의를 빼앗긴다.** `with conn.transaction():`에 붙은 주석("예외 포착 후에도 같은 커넥션으로 다음 실험을 이어가려면")은 PostgreSQL의 "트랜잭션 오류 상태"(InFailedSqlTransaction, 05강 html L153)를 알아야 이해되는 설명이다. 부분 고유 인덱스는 "들어 봤지만 본 적 없는" 개념으로 남아 **"말로만 배운 안전장치"**가 된다.

**③ 처방**

1. **(P0) 미리 당겨 쓴 문법에 "마법 주문" 표시 달기**: nb c5 상단 주석을 바꾼다. 예: `# 🔮 [05강에서 해부] with conn.transaction()은 지금은 '실험 하나가 실패해도 다음 실험을 계속할 수 있게 해 주는 안전 칸막이'로만 기억하세요.` `%s`에도 같은 방식으로 `# 🔮 [04강] 값을 안전하게 끼워 넣는 자리표시자` 주석을 단다. HTML에는 `reading-guide.html` L49의 "초보자 안심 가이드" 박스 형식을 재사용한다.
2. **(P0) 부분 고유 인덱스 시연 셀 추가(약 15줄)**: `post_mid_db.py:96-103`의 `CREATE UNIQUE INDEX ... WHERE ticket_type='REFUND' AND ticket_status IN (...)` 원문을 출력해 보여 준 뒤, 같은 `ORD-2026-1001`에 `PENDING_APPROVAL` 환불 티켓을 두 번 넣어 두 번째에서 `UniqueViolation (uq_active_refund_per_order)`가 나는 실험을 붙인다. **세 번째로 `REJECTED` 티켓은 통과**하는 것까지 보여 주면 "WHERE 절이 붙은 고유성"이 단번에 이해된다.
3. **(P1) nb c3 분할**: (a) DDL 데모만 담은 25줄 셀 → (b) "참고: 카탈로그로 내 테이블 확인하기" 셀. (b)의 `GROUP BY` · `CASE` 쿼리는 `post_mid_db.describe_schema(schema)` 같은 헬퍼로 숨기거나 `SELECT table_name FROM information_schema.tables WHERE table_schema=%s` 한 줄로 단순화한다.

##### 4-2. 🟡 07-02 → 07-03 — JOIN · 집계 과밀과 "설명만 있는" Fan-out (Δ +1.5)

**① 위치**

| 문제 | 위치 |
| :--- | :--- |
| 한 강의에 INNER/LEFT JOIN, `COUNT(*)` 착시, `ON` vs `WHERE` 함정, GROUP BY/HAVING 실행 순서, 조건부 `SUM(CASE ...)`, CTE 3중 사전 집계 | `notebooks/unit-07/03_sql_join_and_group_by.ipynb` nb c1~c11 |
| Fan-out(행 뻥튀기) 함정을 **잘못된 쿼리로 재현하지 않고** CTE 정답만 보여 줌. 마크다운은 "2 × 2 = 4줄"이라고 가정형으로만 설명 | nb c8(md) · c9, html L237-L242 |
| **HTML 누락**: 노트북의 "LEFT JOIN 뒤 WHERE 함정"(nb c4 · c5)이 HTML 강의 본문에 코드 블록으로 없음. HTML 헤더는 `Cell 2` · `Cell 4` · `Cell 8` · `Cell 10`만 있고 `Cell 6`이 빠짐 | html L40 · L97 · L170 · L242 |
| **실습 설명과 코드 불일치**: nb c10 마크다운과 html L311 미션은 "WHERE(집계 전 판본 필터)와 HAVING(집계 후)"이라고 하지만, nb c11 코드는 `LEFT JOIN ... ON ... AND (NOT %s OR o.manual_version='v2.0')`처럼 **`ON` 절**을 쓴다 | nb c10 · c11 |

**② 근본 원인**: JOIN은 비전공자가 SQL에서 가장 많이 막히는 지점이다(테이블 두 개를 머릿속에 동시에 올리는 공간 추론이 필요하다). 함정 3개(INNER의 행 소실, `COUNT(*)` 착시, `WHERE`가 LEFT를 INNER로 바꾸는 현상)를 연달아 맞은 뒤 CTE까지 가면 **"규칙 목록 암기"로 바뀐다.** Fan-out은 "부풀려진 숫자"를 직접 보지 않으면 CTE가 왜 필요한지 납득되지 않는다. 실습 설명과 코드가 어긋나면 학습자는 자기가 틀렸다고 생각한다.

**③ 처방**

1. **(P0) Fan-out 나쁜 예 셀 추가(약 12줄)**: `customers LEFT JOIN orders LEFT JOIN thread_sessions`를 그대로 `SUM(amount_krw)` 해서 `user_alice`의 합계가 147,000원이 아니라 294,000원으로 부풀려지는 것(스레드 1개면 동일, 2개 이상일 때 배수)을 보여 준다. 시드에는 `user_alice`의 스레드가 1개이므로, **스레드 1건을 임시로 추가한 트랜잭션 안에서 실험하고 롤백**하는 방식이 깔끔하다.
2. **(P0) 실습 문구 정정**: nb c10 · html L311의 "WHERE"를 "**LEFT JOIN의 ON 절(집계 전 필터)**"로 바꾼다. 또는 코드를 `WHERE` 버전과 `ON` 버전 두 줄로 토글하게 만든다(그러면 앞 절의 함정 복습도 된다).
3. **(P1) HTML에 `Cell 6`(ON vs WHERE) 섹션 복원**: 이 강의에서 가장 실무적인 함정이다.
4. **(P2) CTE 360° 카드(nb c9)를 "심화(선택)"로 표시**: 06강 이후 Unit 08-02의 `get_order_detail`에서 JOIN이 다시 나오는 시점에 재방문을 권한다.

##### 4-3. 🟠 07-04 → 07-05 — 트랜잭션 개념 17종과 재현하지 않는 동시성 (Δ +1.5)

**① 위치**

| 문제 | 위치 |
| :--- | :--- |
| 학습 목표 4개에 SAVEPOINT · `FOR UPDATE` · `READ COMMITTED` · Dirty Read까지 포함 | `notebooks/unit-07/05_transactions_commit_rollback_isolation.ipynb` nb c0 |
| ACID 4성질 + WAL 표(html L217-L241)와 Dirty Read → Lost Update → FOR UPDATE → 데드락의 3단 인과 고리(html L205-L210) | html |
| **`FOR UPDATE` 데모가 동시성을 보여 주지 않음**: `request_refund_idempotent(conn_a, "ORD-2026-1001", ...)`는 **이미 `REFUND_PENDING` 상태인 주문을 순차로 한 번 더 호출**하는 것이다. `FOR UPDATE`가 없어도 상태 검사(`if row["order_status"] != "DELIVERED"`)만으로 똑같이 `SKIPPED`가 나온다. 즉 **이 출력은 행 잠금의 효과가 아니라 멱등성 검사의 효과다** | nb c9 (43줄), html L247 · L299 |
| 같은 셀에 헬퍼 함수 정의 + 두 세션 Dirty Read 데모 + 중복 환불 검증 3가지가 섞임 | nb c9 |
| 부분 고유 인덱스 `uq_active_refund_per_order`가 바로 "중복 환불 차단"의 DB 차원 최후 방어선인데, 이 강의에서 언급도 시연도 없음 | 전체 |

**② 근본 원인**: 원자성(앞 절반)은 "반쪽 변경 사고 → 자동 롤백"이라는 훌륭한 대조 실험(nb c3 vs c5) 덕분에 잘 전달된다. 문제는 뒷절반이다. 격리 수준과 잠금은 **두 개의 동시 실행 흐름을 상상해야 하는 개념**인데 실험이 순차 실행이어서, 학습자는 "FOR UPDATE를 붙이면 중복이 막힌다"는 **잘못된 인과**를 배운다. 출력은 맞지만 이유가 틀린 상태다.

**③ 처방**

1. **(P0) 잠금 대기를 눈으로 보여 주는 실험(스레드 없이, 약 20줄)**:
   ```python
   with get_schema_conn(SCHEMA) as conn_a, get_schema_conn(SCHEMA) as conn_b:
       with conn_a.transaction():
           conn_a.execute("SELECT order_status FROM orders WHERE order_id=%s FOR UPDATE;", ("ORD-2026-1004",))
           try:
               with conn_b.transaction():
                   conn_b.execute("SET LOCAL lock_timeout = '500ms';")
                   conn_b.execute("SELECT order_status FROM orders WHERE order_id=%s FOR UPDATE;", ("ORD-2026-1004",))
           except psycopg.errors.LockNotAvailable:
               print("세션 B: 세션 A가 잡은 행 잠금 때문에 0.5초 대기 후 포기!")
   ```
   "잠금이 걸린 행에 두 번째 손님이 들어오면 기다린다"를 **에러 이름으로 확인**하게 한다.
2. **(P0) "따닥" 중복 클릭 방어 3중 비교 표**: ① 상태 검사(앱 코드) ② `FOR UPDATE`(직렬화) ③ 부분 고유 인덱스(DB 최후 방어선). ③은 4-1의 실험을 여기서 재사용한다.
3. **(P1) nb c9를 2셀로 분할**: (a) Dirty Read 두 세션 관찰 → (b) `request_refund_idempotent` 정의와 검증.
4. **(P2) 데드락은 "읽을거리 콜아웃"으로 격하**: 지금은 원리 설명만 있고 실습이 없다. 05강 범위에서는 "트랜잭션 안에서 LLM을 호출하지 말라"(html L305)는 실무 원칙 하나면 충분하다.

##### 4-4. 🔴 07-05 → 07-06 — 동기 SQL에서 비동기 동시성 + 제너레이터로 넘어가는 질적 절벽 (Δ +1.5)

**① 위치**

| 문제 | 위치 |
| :--- | :--- |
| 서두에서 "징검다리 3가지"로 `async with`, `create_task` + `nonlocal`, `@asynccontextmanager` + `yield`를 한 단락에 소개 | `notebooks/unit-07/06_async_psycopg_pool_and_session_lifecycle.ipynb` nb c0, html L34-L35 |
| **56줄 측정 셀**: `async def` 안에 `async def` 하트비트 2개(클로저 + `nonlocal`), `create_task`, 동기 블로킹 측정, `async with pool` 안의 `async def one_async_query` 내부 클로저 + `async with pool.connection()` + `async with aconn.cursor()`, `gather`, 최상위 `await`. **최대 들여쓰기 5단** | nb c3, html `Cell 4` L76 |
| `async with AsyncConnectionPool(..., open=False) as pool:` 바로 다음 줄에 `await pool.open(wait=True)`. "`open=False`인데 `async with`가 열고, 또 `open()`을 부른다"는 순서가 학습자에게 모순처럼 보임. 툴팁(html `data-tip`)은 "권장 패턴"이라고만 함 | nb c5 |
| **83줄 수명주기 셀**: `@asynccontextmanager` 안에 `async with pool.connection()` → `try:` → `async with aconn.transaction():` → `yield aconn` → `except` → `finally`. **최대 들여쓰기 6단**. 시나리오 A · B, 최종 검증까지 한 셀 | nb c7, html `Cell 8` L241 |
| `get_db_conn(pool, lifecycle_log)`에 교육용 `lifecycle_log` 인자가 붙어 있어 **Unit 09 FastAPI `Depends(get_db_conn)`와 시그니처가 달라짐**. 마크다운은 "그대로 사용"이라고 함 | nb c6 · c7 |
| Part A 66개 노트북에서 `yield` · `contextmanager` 등장 0건 (§2-2) | — |

**② 근본 원인**: 07-01~05의 인지 부하는 **SQL 의미론**(무엇이 저장되고 무엇이 거부되는가)이었다. 07-06은 갑자기 **파이썬 실행 모델**(이벤트 루프가 언제 제어권을 넘기는가, 제너레이터가 어디서 멈췄다가 재개하는가)로 바뀐다. 한 줄 `yield aconn`을 이해하려면 **이벤트 루프 → 풀 → 커넥션 → 트랜잭션 → 제너레이터 일시정지**라는 5개 실행 계층을 동시에 머릿속에 올려야 한다. 비전공자에게 `yield`는 "return인데 함수가 끝나지 않는" 직관에 반하는 개념이다. 이것을 `async`와 동시에 처음 만나면 **둘 중 무엇 때문에 이해가 안 되는지조차 구분할 수 없다.**

**놓친 다리**: 학습자는 01~05강 내내 `with get_schema_conn(SCHEMA) as conn:`을 수십 번 썼다. 그 정체가 바로 **`post_mid_db.py:246-259`의 동기 `@contextmanager` + `yield conn` + `finally: conn.close()`**이다. 바로 아래 `post_mid_db.py:262-277`의 `open_async_schema_pool`은 같은 모양의 비동기판이다. **이미 써 본 도구의 뚜껑을 여는 것**이 가장 낮은 계단인데, 07-06은 이 다리를 쓰지 않는다.

**③ 처방**

1. **(P0) "뚜껑 열기" 프라이머 셀 신설(07-06 첫 실습 셀 앞, 약 20줄 + 설명)**:
   - `inspect.getsource(get_schema_conn)`로 `post_mid_db.py:246-259`를 출력한다.
   - 아주 작은 순수 파이썬 예제로 `yield` 앞 · 중 · 뒤에서 무엇이 언제 찍히는지 본다(`print("대여")` → `yield` → `print("반납")`). DB도 `async`도 없이.
   - 그다음 `open_async_schema_pool`(`post_mid_db.py:262-277`)과 줄 단위로 나란히 비교하는 표를 둔다: `def`→`async def`, `with`→`async with`, `conn.close()`→`await pool.close()`.
2. **(P0) nb c3(56줄) 3분할**:
   - (a) DB 없는 하트비트 데모: `create_task` + `nonlocal` + `asyncio.sleep`만으로 "루프가 살아 있다"를 보여 준다(15줄).
   - (b) 동기 `pg_sleep` × 5 → 하트비트 0회(15줄).
   - (c) 비동기 풀 + `gather` → 하트비트 증가(20줄). 내부 함수 `one_async_query`는 셀 최상위 `async def`로 끌어올려 들여쓰기를 3단 이하로 줄인다.
3. **(P1) nb c5의 `open=False` + `async with` + `open(wait=True)` 정리**: `open_async_schema_pool`(이미 01~05강 헬퍼 계열)을 그대로 쓰거나, 주석으로 순서를 설명한다("`open=False`는 생성자가 몰래 열지 못하게 막는 것, `await pool.open(wait=True)`는 최소 연결이 실제로 준비될 때까지 기다리는 것").
4. **(P1) nb c7(83줄) 분할**: (a) `get_db_conn` 정의만(로그 인자 없이 **Unit 09와 같은 시그니처** + 별도 `print`) → (b) 시나리오 A(예외 · 롤백) → (c) 시나리오 B(정상 · 커밋) + 검증. "Unit 09에서는 로그 인자가 빠진다"를 한 줄 명시한다.
5. **(P2) 시수 조정 제안**: 07-02(5.0)와 07-04(5.5)는 비교적 여유가 있다. 각 30분씩 덜어 07-06을 5h로 늘리는 대안을 검토한다(전체 24h 유지).


### 3-8. Unit 08 · 컨텍스트 엔지니어링·에이전트 런타임 (56~68일차 · 104h)

**요약**: 강의 17편 · 평균 **6.97** · 최고 9.5 (08-03b) · S 2건 (08-03(+2.0), 08-03b(+2.0)) · M 3건 (08-06(+1.5), 08-08(+1.5), 08-13(+1.5))

#### 3-8-1. 강의별 전수 표

| 강의 ID | 제목 | 체감 난이도 | 샤드 Δ | 정규화 Δ | 판정 | 최대 셀 / 총 코드 | 신규 개념 | 핵심 병목 요약 |
|---|---|---|---|---|---|---|---|---|
| **08-00** | 단원 도입: 컨텍스트 엔지니어링 4대 축 | 3.5 | — | (인덱스) |  | 17 (미리보기) / 17 | 8 | 4대 축 비유는 탁월하다. 로드맵 표에서 03b를 4h로 배정한 것이 이후 절벽의 씨앗 |
| **08-01** | Function Calling과 수동 도구 루프 | 5.0 | −3.5 (안도 구간) | −3.5 (vs 07-06) |  | 71 (nb c3, 데이터 위주) / 199 | 10 | 잘 설계된 기초. 제목은 "while 루프"인데 코드는 `for range` |
| **08-02** | Retriever Tool + PostgreSQL 조회 도구 | 5.5 | +0.5 | +0.5 |  | 84 (nb c5) / 213 | 7 | 도구 3종을 한 셀(84줄)에 정의. `sanitize_untrusted_data`(14강) 미리 사용 |
| **08-03** | 수동 루프 vs ToolNode vs `create_agent`와 실행 정책 | **7.5** | **+2.0** 🔴 | +2.0 | **S** | 73 (nb c9) / 292 | 18 | "미들웨어" 정의 없이 5종 투입. `@wrap_tool_call(request, handler)` 양파 개념 첫 등장 |
| **08-03b** | `create_agent` + 미들웨어 · 조합으로 구현하는 에이전틱 워크플로우 5단계 | **9.5** | **+2.0** 🔴🔴 | +2.0 | **S** | **85** (nb c11) / **458** | **24** | 4h 안에 셀 6개 모두 65줄 이상. 08-11 · 08-15 · 10B 개념을 선행 투입. Unit 04 브리지 없음. 연출된 반려 루프 |
| **08-04** | SKILL.md와 단계적 공개 | 5.5 | −4.0 (급락) | −4.0 |  | 85 (nb c5, 데이터 위주) / 212 | 8 | 8h에 26.5줄/h로 저밀도. 03b 직후라 가장 큰 안도 구간 |
| **08-05** | 상시 적재 vs 온디맨드 Skill 토큰 예산 | 5.5 | 0 | 0 |  | **122** (nb c3, SOP 데이터) / 332 | 6 | 122줄 셀은 SOP 9개 딕셔너리 리터럴이 대부분. 로직 부담은 낮음 |
| **08-06** | 단기 메모리 압축(`trim_messages` · `RemoveMessage` · 요약) | 7.0 | **+1.5** 🔶 | +1.5 | **M** | 87 (nb c11) / 284 | 15 | 커스텀 요약 그래프 + 내장 미들웨어 2종 + 관측 훅을 한 셀에 묶음 |
| **08-07** | 교차 스레드 장기 기억 Store와 네임스페이스 | 6.0 | −1.0 | −1.0 |  | 51 (nb c7) / 197 | 11 | `InjectedStore` + `Annotated` + `RunnableConfig` 주입 |
| **08-08** | 런타임 동적 컨텍스트와 3단계 격리 검증 | **7.5** | **+1.5** 🔶 | +1.5 | **M** | 88 (nb c3) / 316 | 17 | 신원 주입 3방식이 혼재. 5절에서 `@dataclass` · `@dynamic_prompt` · `ToolRuntime[T]` · 임베딩 인덱스를 한꺼번에 투입 |
| **08-09** | MCP 구조와 FastMCP 서버 | **8.0** | +0.5 | +0.5 |  | 59 (nb c11) / 239 | **22** | `stdio_client` → `ClientSession` 3중 `async with`, subprocess · 소켓 · 헬스체크. 검증하지 않는 Bearer 토큰 |
| **08-10** | MCP 클라이언트와 동적 도구 노출 제어 | 7.0 | −1.0 | −1.0 |  | 90 (nb c3, 데이터 위주) / 284 | 12 | `lambda _n=name` 늦은 바인딩 트릭 설명 없음. 비동기 인터셉터와 비동기 `@wrap_model_call` |
| **08-11** | 서브에이전트 위임과 컨텍스트 오염 차단 | **8.0** | +1.0 (5절 국소 절벽) | +1.0 |  | 98 (nb c3, 데이터 위주) / 316 | 14 | `Command.PARENT` 핸드오프, 부모·자식 그래프, `runtime.state` 조작 |
| **08-12** | 단일 vs 서브에이전트 토큰 · 호출 기록 감사 | 6.0 | −2.0 | −2.0 |  | 87 (nb c3) / 228 | 6 | 측정 위주. `usage_metadata` 합산식이 5회 반복됨 |
| **08-13** | HITL: `HumanInTheLoopMiddleware` 4대 결정 | 7.5 | **+1.5** 🔶 | +1.5 | **M** | **125** (nb c7) / **501** | 20 | 중첩 `resume` 페이로드 · 1:1 순서 매핑 · `when=lambda` · 저수준 `interrupt()`. 12h라 시간당 부담은 중간 |
| **08-14** | 간접 인젝션 방어와 `PIIMiddleware` · 4계층 방어 | 7.5 | 0 | 0 | Q 4h 과밀 | 95 (nb c9) / 325 | 14 | 4h에 81줄/h. `@before_agent` · `@after_agent` 첫 등장. 전역 `SESSION_GUARD`가 08강의 경고와 모순 |
| **08-15** | GEV와 타입 안전 도구 계약 | 7.5 | 0 | 0 | Q 4h 과밀 | 114 (nb c7) / 351 | 13 | 4h에 88줄/h. 중첩 삼항 람다 라우팅, 연출된 첫 시도, 평가자 프롬프트에 정답 수치 노출 |
| **08-16** | Trajectory와 외부 상태 단언 | **8.0** | +0.5 | +0.5 |  | **188** (nb c5) / 423 | 13 | 과정 최대 셀(188줄). 거의 같은 4개 함수가 복붙됨. 가짜 모델 서브클래싱 설명 없음 |

#### 3-8-2. 곡선 형태

**03b 첨탑(9.5)** 직후 04에서 −4.0으로 급락, 06·08·13 **M**, 13~16은 7.5~8.0 거버넌스 고원입니다. ≥60줄 셀 **35개**로 과정 최다입니다. 시나리오 도메인이 17강 동안 8번 바뀝니다.

#### 3-8-3. 절벽 해부 (원문 보존 · 출처: 샤드 3 §4 (4-1~4-11))

> 아래 블록은 샤드 원문입니다. 블록 안의 `§`·`C`·`처방 N` 번호는 해당 샤드의 내부 번호이고, 나머지 절은 부록 C에 있습니다.

##### 4-5. 🟠 08-02 → 08-03 — "미들웨어"를 정의하지 않은 채 미들웨어 5종 투입 (Δ +2.0)

**① 위치**

| 문제 | 위치 |
| :--- | :--- |
| 수동 루프 · StateGraph+ToolNode · `create_agent` 3방식 대조 + 도구 정의를 한 셀(71줄)에 | `notebooks/unit-08/03_toolnode_and_create_agent.ipynb` nb c5, html `In [3]` L131 |
| `ModelFallbackMiddleware` + `ToolRetryMiddleware`(인자 6개) + `@wrap_tool_call def handle_domain_tool_error(request, handler)` 를 한 셀(73줄)에 | nb c9, html `In [5]` L268 |
| **"미들웨어"의 정의 · 실행 위치 · 훅 종류에 대한 설명이 없음**. html L263-L265 한 단락이 "복원력 미들웨어를 조립할 수 있다"고만 함. `request` · `handler`가 무엇인지(요청 객체와 "다음 단계 호출 함수") 설명 없음 | html L263 |
| 일부러 존재하지 않는 모델명 `"gpt-4o-invalid-primary"`로 폴백을 유발하는데 그 의도를 코드 주석으로 밝히지 않음(출력 해설 html L354에만) | nb c9 |
| `llm.bind(parallel_tool_calls=False)`, `exit_behavior="continue"` vs `"end"`, `GraphRecursionError`, "슈퍼스텝" 용어 | nb c11 · c13 |
| **실습 미션 불일치**: html L456은 "`ToolCallLimitMiddleware`의 `run_limit`을 1→3으로 바꿔 보라"고 하지만, 실습 셀 nb c13에는 해당 미들웨어가 없다(`stream_mode` 추적 셀) | html L456 vs nb c13 |

**② 근본 원인**: 미들웨어는 Unit 08 후반 전체(03b · 06 · 08 · 10 · 13 · 14)를 관통하는 **핵심 추상화**다. 그런데 첫 등장에서 정의 없이 "써 보기"부터 시작한다. 특히 `handler(request)`는 **"내가 감싸는 바깥 껍질이고, `handler`를 부르면 안쪽(실제 도구 실행)으로 들어간다"는 양파(onion) 모델**을 알아야 이해된다. 학습자는 `try: return handler(request)`를 문법 패턴으로 외울 뿐 **왜 감쌀 수 있는지**를 모른 채 03b의 `@wrap_model_call`과 `request.override(...)`로 넘어간다.

**③ 처방**

1. **(P0) "미들웨어 훅 지도" 1장 신설**(08-03 2-2절 앞, 또는 `unit-08/index.html`에 고정 섹션): 에이전트 1회 실행 타임라인 위에 6개 훅을 배치한 SVG/표를 만든다.

   | 훅 | 실행 시점 | 데코레이터 시그니처 | 반환 의미 | 첫 등장 |
   | :--- | :--- | :--- | :--- | :--- |
   | `before_agent` | 전체 실행 시작 1회 | `(state, runtime)` | 상태 갱신 dict / `jump_to` | 08-14 |
   | `before_model` | 매 모델 호출 전 | `(state, runtime)` | 상태 갱신 dict | (미사용) |
   | `wrap_model_call` | 모델 호출을 감쌈 | `(request, handler)` | `handler(request)` 결과 | 08-03b |
   | `after_model` | 매 모델 응답 후 (**역순 실행**) | `(state, runtime)` | 상태 갱신 / `jump_to` | 08-03b |
   | `wrap_tool_call` | 도구 실행을 감쌈 | `(request, handler)` | `ToolMessage` / `Command` | 08-03 |
   | `after_agent` | 전체 실행 종료 1회 | `(state, runtime)` | 상태 갱신 / `jump_to` | 08-14 |

   이후 모든 강의의 미들웨어 코드 옆에 "🗺️ 훅 지도 ③번(wrap_model_call)" 같은 앵커를 단다.
2. **(P0) nb c9 3분할**: (a) `ModelFallbackMiddleware` 단독(주석: "일부러 없는 모델명을 넣어 1차 실패를 만든다") → (b) `ToolRetryMiddleware` 단독(재시도 횟수 출력) → (c) `@wrap_tool_call` 단독. 각 셀 25줄 안팎으로 만든다.
3. **(P1) 실습 미션 정정**: html L456의 2번 미션을 nb c11 셀 대상으로 고치거나, 실습 셀에 `RUN_LIMIT` 변수를 추가한다.
4. **(P2)** 제목 · 표에 쓰인 "수동 while 루프"를 코드(`for _ in range(6)`)와 맞춘다(08-01도 같음).

##### 4-6. 🔴🔴 08-03 → 08-03b — 과정 최대 절벽: 배치 · 인지 부하 종합 평가 (Δ +2.0, 9.5)

###### (a) 정량 증거

| 지표 | 08-03b | Unit 07~08 평균 | 비고 |
| :--- | :---: | :---: | :--- |
| 배정 시수 | **4h** (57일차, 08-03과 같은 날) | 5.4h | `unit-08/index.html` L177-L181 |
| 총 코드 줄수 | **458** | 279 | 08-13(501줄 · 12h) 다음으로 많음 |
| 시간당 코드 줄수 | **114.5줄/h** | ~50줄/h | **2위(08-15, 87.75)보다 30% 높음** |
| 55줄 이상 셀 | **6개 / 코드 셀 7개** (c1 65, c3 77, c5 75, c7 71, c9 68, c11 85) | 평균 2개 | 실습 셀을 뺀 **모든 셀**이 55줄 이상 |
| 신규 개념 수 | **~24** | ~12 | 시간당 6개, 08-03의 1.3배 |
| 이후 재참조 | **0건** | — | 04~16강 HTML 어디에도 "03b"가 없음 |
| 전반부 브리지 | **0건** | — | Unit 04(11개 노트북)가 정확히 같은 5패턴을 다뤘는데 언급 없음 |

###### (b) 셀별 해부: 무엇이 한 강의에 몰렸나

| 셀 | 패턴 | 이 셀에서 처음 등장하는 것 | 정식으로 가르치는 곳 | 문제 |
| :--- | :--- | :--- | :--- | :--- |
| nb c1 (65) | 준비 | `TodoListMiddleware` · `after_model` · `wrap_model_call` 등 import 5종 (c9 · c11에서야 쓰임) | — | 쓰기 전에 미리 import → "이게 다 뭐지" 불안 |
| nb c3 (77) | ① Chaining | `response_format=Pydantic` → `result["structured_response"]`, `Field(default=...)` 9개, `model_dump()` · `model_dump_json()` | 이후 08-11 · 08-12에서 재사용(설명 없음) | 구조화 출력이 `create_agent`의 반환 키로 나오는 방식에 대한 설명 없음 |
| nb c5 (75) | ② Routing | `@wrap_model_call`, `request.messages`, **`request.override(model=, system_prompt=, tools=)`**, 감사 로그 조건 `not isinstance(request.messages[-1], ToolMessage)` | 이후 08-06 · 08-10에서 관측용으로만 | `fast_llm`과 `deep_llm`이 **둘 다 `gpt-4o-mini`이고 `max_tokens`만 다름** → "저렴한 모델로 라우팅"이라는 교훈을 실제로 보여 주지 못함. 감사 로그 조건은 "도구 왕복 후 재호출 시 중복 기록 방지"라는 미묘한 의도인데 설명 없음 |
| nb c7 (71) | ③ Parallelization | `ainvoke`, `asyncio.gather`, Jupyter 최상위 `await`, `perf_counter` 벤치마크, **음성 대조군** `try: ...; raise AssertionError ... except ValueError:` 패턴 | `gather`는 Unit 04-05 · 06(약 45일 전), 07-06 | 음성 대조군 패턴은 테스트 공학에서 쓰는 관용구라 초보자가 읽기 매우 어렵다. 실행마다 배속이 달라지는데("관찰치") 교훈의 근거가 흔들림 |
| nb c9 (68) | ④ Orchestrator-Workers | **`@tool`로 감싼 하위 `create_agent` = 서브에이전트 위임**, **`TodoListMiddleware`(`write_todos` 도구 · `todos` 상태 키)**, `ToolCallLimitMiddleware`가 `write_todos`까지 집계 | 서브에이전트는 **08-11**(이틀 뒤), TodoList는 **Unit 10B**(Deep Agents) | 컨텍스트 축 ④의 핵심을 축 ①보다 먼저 써 버림 → 08-11의 "아하!" 순간을 빼앗음 |
| nb c11 (85) | ⑤ Evaluator-Optimizer | **`@after_model(can_jump_to=["model"])`**, `(state, runtime)` 시그니처, **`jump_to`**, 평가 피드백을 `HumanMessage`로 주입, `max((i for i, m in enumerate(...) if ...), default=0)` 제너레이터 식, `next((json.loads(...) for m in reversed(...) if ...), None)`, 정규식 `findall` 튜플 언패킹, **"after_model은 역순 실행" 규칙**, `"Model call limits exceeded"` 문자열 탐지 | `jump_to`는 **08-14**(`before_agent`), Evaluator 패턴은 **08-15**(GEV) | 한 셀에 파이썬 고급 관용구 3개 + 미들웨어 실행 순서 규칙 + 루프 제어. **시스템 프롬프트가 "첫 초안은 조항 코드나 금액을 생략하라"고 실패를 연출하는데 HTML 해설(L642)은 이를 밝히지 않음**(§7-1) |

###### (c) 학습자 관점의 실패 시나리오

1. **오전(08-03)**: `create_agent`를 처음 쓰고, 미들웨어라는 단어를 처음 듣고, `@wrap_tool_call`을 따라 친다.
2. **오후(08-03b) 1시간 차**: Chaining(c3)은 Unit 04-01을 기억하면 따라온다. 그러나 기억을 되살려 주는 문장이 없다.
3. **2시간 차**: Routing(c5)에서 `request.override`가 나오면서 "오전의 `request`와 같은 것인가?"라는 질문이 생긴다. 답이 없다.
4. **3시간 차**: Parallel(c7)에서 `async`가 다시 나온다. 07-06(이틀 전)의 기억에 기대야 한다. Orchestrator(c9)에서 `write_todos`라는, 정의하지 않은 도구가 갑자기 호출된다(미들웨어가 자동 주입한다는 사실을 모름).
5. **4시간 차**: Evaluator(c11)의 85줄. `jump_to`, 역순 실행, 연출된 초안까지 겹치면 **대부분의 학습자는 실행만 하고 이해는 포기**한다.
6. **다음 날(08-04)**: 난이도가 −4.0 떨어지면서, 학습자는 03b를 "넘긴 강의"로 기억 속에서 지운다. 08-11 · 08-14 · 08-15에서 같은 개념이 다시 나와도 03b를 가리키는 링크가 없어 **재연결이 일어나지 않는다.**

###### (d) 배치 평가 — 왜 지금 위치가 문제인가

- **장점(인정할 점)**: `create_agent`를 배운 직후에 "같은 도구로 5패턴을 어떻게 짜는가"를 보여 주는 것은 Unit 04(손코딩 워크플로)와 Unit 08(에이전트 런타임)을 잇는 **좋은 다리 아이디어**다. html L30-L34의 "단일 루프 미들웨어(②⑤) vs 다중 `create_agent` 조합(①③④)" 기준은 설계 원칙으로도 탁월하다.
- **치명적 단점**: 그 다리를 놓는 데 필요한 부품(미들웨어 훅 체계, 구조화 출력, 서브에이전트 격리, 루프 점프)이 **이 시점에 하나도 갖춰져 있지 않다.** 결과적으로 03b는 "다리"가 아니라 **"미리 보기 예고편을 4시간 동안 직접 조립하라"는 과제**가 된다.

###### (e) 처방 — 3가지 재설계 옵션

**옵션 A (권장): 2분할 + 재배치** · 예상 공수: 노트북 2개 재구성 + HTML 2편, 약 1.5일

| 새 강의 | 위치 · 시수 | 내용 | 효과 |
| :--- | :--- | :--- | :--- |
| **08-03b-1 "미들웨어 지도와 Chaining · Routing"** | 03 직후 · 4h(그대로) | ① 미들웨어 훅 지도(§4-5 표) + Unit 04-01~04 복습 박스 ② Chaining(c3) ③ Routing(c5, `fast_llm`을 진짜 다른 모델로 바꾸거나 "모델 교체 자리" 주석) | 08-03의 `@wrap_tool_call`과 짝을 이루는 `@wrap_model_call`만 다뤄 **계단 한 칸**으로 줄어듦 |
| **08-12b "조합 패턴: Parallel · Orchestrator-Workers"** | 12 직후 · 3h | ③ Parallel(c7) ④ Orchestrator(c9). 서브에이전트(08-11)를 배운 뒤이므로 "c9 = 08-11 패턴의 다중 워커 버전"으로 설명 가능. **`TodoListMiddleware`는 "Unit 10B 예고" 콜아웃으로 격하**하거나 제거 | 서브에이전트 개념을 다시 쓰는 강화 학습이 됨 |
| **08-15 확장 "GEV 구현 2방식"** | 15 · 4h → 6h | ⑤ Evaluator(c11)를 15의 "방식 2: `@after_model` 미들웨어판"으로 편입. 14에서 `before_agent`/`after_agent` + `jump_to`를 배운 뒤이므로 연결이 자연스러움 | 같은 패턴의 두 구현을 비교하는 고급 학습으로 승격 |

시수 원천: 04강(8h · 26.5줄/h)과 05강(8h · 41.5줄/h)을 각 6.5h로 압축 → 3h 확보, 09강(8h · 29.9줄/h)을 7h로 → 1h 확보. **Unit 08 총 104h 유지**.

**옵션 B (차선): 위치 유지 + 시수 · 범위 조정** · 약 0.5일
- 03b를 **8h(57~58일차)**로 늘리고 04 · 05를 각 6h로 줄인다.
- c9의 `TodoListMiddleware`를 제거한다(시스템 프롬프트로 계획 수립만 지시).
- c11 상단에 "⚠️ 이 셀은 08-14(`jump_to`) · 08-15(GEV)의 예고편입니다. 지금은 실행 흐름만 관찰하세요" 박스를 단다.
- **Unit 04 브리지 표** 추가: `04-01 single_call_vs_prompt_chaining` ↔ c3, `04-03 routing_classification` ↔ c5, `04-06 parallelization` ↔ c7, `04-07~08 orchestrator/workers` ↔ c9, `04-09 evaluator_optimizer_loop` ↔ c11. **"Unit 04에서 손으로 짠 것을 `create_agent`가 어떻게 흡수하는가"**라는 한 문장 프레이밍만으로도 인지 부하가 크게 줄어든다.

**옵션 C (최소 공수): Unit 08 맨 끝으로 이동 → "통합 복습 캡스톤"** · 약 0.3일
- 파일 순서와 일차만 바꿔 16강 다음(68~69일차)에 둔다. 모든 선수 개념(미들웨어 훅 · 서브에이전트 · `jump_to` · Evaluator)이 갖춰진 뒤라서 **03b가 "총정리"로 변신한다.** 9.5였던 체감 난이도는 약 7.0으로 내려갈 것으로 추정한다.
- 단점: "패턴 5종" 프레임워크가 단원 초반의 설계 언어로 쓰이지 못한다. 그래도 지금은 이후 강의가 03b를 전혀 참조하지 않으므로 **실제로 잃는 것이 거의 없다.**

**어느 옵션이든 공통 필수(P0)**
1. c11의 연출 사실 공개: html L642 해설에 "※ 시스템 프롬프트로 첫 초안이 일부러 불완전하게 나오도록 유도했습니다(평가기 동작을 결정론적으로 보여 주기 위한 연출)"를 추가한다.
2. c1의 import를 각 셀로 분산한다(쓰는 셀에서 import).
3. c7의 음성 대조군 블록을 함수 `assert_rejects_empty_reports()`로 감싸고 주석 3줄로 의도를 설명한다.
4. 04~16강에서 같은 개념이 나올 때 "↩️ 03b ④에서 처음 보았던 패턴" 역참조 링크를 단다(08-11 html L407, 08-14 html L371, 08-15 html L320 등).

##### 4-7. 🟡 08-05 → 08-06 — 압축 기법 3종 + 내장 미들웨어 2종을 한 셀에 (Δ +1.5)

**① 위치**
- `notebooks/unit-08/06_short_term_compaction_trim_and_summary.ipynb` nb c11 (87줄, html `In [6]` L364): `SummarizationMiddleware`(`trigger=("messages", 6)`, `keep=("messages", 2)` 튜플 문법) 데모 + `ContextEditingMiddleware(ClearToolUsesEdit(trigger=180, keep=1, placeholder=...))` 데모 + 관측용 `@wrap_model_call inspect_edited_context` + 두 데모를 함께 검증하는 단언이 **한 셀**에 있다.
- nb c7 (58줄): `class CompactState(MessagesState): summary: str`(TypedDict 상속), `route_compaction`의 반환 타입이 `Literal["summarize_node", "__end__"]`인데 실제로는 `END` 상수를 반환한다(같은 값이지만 학습자는 둘을 다른 것으로 인식). `while keep_from > 0 and not isinstance(...)`로 경계를 찾는 로직.
- `trim_messages` 옵션 5개(`strategy`, `allow_partial`, `start_on`, `include_system`, `token_counter`)를 한 번에 설명한다(html L117-L172 표는 좋음).

**② 근본 원인**: nb c3~c9의 흐름("나이브 슬라이싱 사고 → 안전 트리밍 → 수동 요약 그래프 → 5턴 검증")은 **훌륭한 문제→해결 서사**다. 그런데 c11에서 "사실 이건 내장 미들웨어가 다 해 줍니다"가 서로 무관한 두 미들웨어와 함께 한꺼번에 나오면서 서사의 끝이 흐려진다. `@wrap_model_call`은 03b에서 딱 한 번 본 문법이다.

**③ 처방**
1. **(P1) nb c11 2분할**: (a) `SummarizationMiddleware`: "c7~c9에서 손으로 만든 것 = 이 한 줄"이라는 대응 주석을 단다. (b) `ContextEditingMiddleware`: "요약(LLM 비용 발생) vs 치환(비용 $0)" 비교 표를 함께 둔다.
2. **(P2) `"__end__"`와 `END` 통일**: 반환 타입을 `Literal["summarize_node", END]`로 쓸 수 없으므로 주석 `# END 상수의 실제 문자열 값이 "__end__"입니다`를 추가한다.
3. **(P2)** 관측 훅 `inspect_edited_context` 옆에 "🗺️ 훅 지도 ③ wrap_model_call — 모델이 실제로 받는 메시지를 엿보는 용도" 앵커를 단다.

##### 4-8. 🟠 08-07 → 08-08 — 신원 주입 API 3종 혼재 + 5절 과밀 (Δ +1.5)

**① 위치**

| 문제 | 위치 |
| :--- | :--- |
| 88줄 셀: 시드 데이터 40줄 + 인증 게이트 + 동적 프롬프트 조립기. **쓰지 않는 import**(`RemoveMessage`) 포함 | `notebooks/unit-08/08_runtime_context_and_3step_isolation_test.ipynb` nb c3, html `In [2]` L70 |
| 노드 시그니처 `def runtime_agent_node(state, config: RunnableConfig, *, store: BaseStore)`. 키워드 전용 인자(`*`)를 써야 그래프가 자동 주입한다는 "마법 규칙"이 html L179 한 문장으로만 설명됨 | nb c5 |
| **5절(84줄)**: `@dataclass(frozen=True)`, `InMemoryStore(index={"dims": 1536, "embed": OpenAIEmbeddings(...)})`, `@dynamic_prompt` + `ModelRequest` + `request.runtime.context`, `ToolRuntime[CoachRuntimeContext]`(제네릭 대괄호), `runtime.store.search(..., query=, limit=)`, `h.score`, `create_agent(context_schema=, store=)`, `invoke(..., context=...)` | nb c11, html `In [6]` L385, 설명은 L380-L382 한 단락 |
| 5절 단언(assert)이 **에이전트 응답이 아니라 `semantic_store.search()` 직접 호출 결과**를 검사함. 에이전트가 올바르게 동작했는지는 검증하지 않음 | nb c11 마지막 |
| **API 변동**: 07강은 `config["configurable"]["user_id"]` + `InjectedStore`, 08강 1~4절은 같은 방식 + 노드 시그니처 주입, 08강 5절은 "LangChain 1.5 표준 `ToolRuntime`"(html L380). **앞의 방식이 구식인지, 둘 다 정본인지 판정이 없음**. 이후 08-11은 `ToolRuntime`을 `.state` · `.tool_call_id` 용도로 재사용함(08강에서는 `.context` · `.store`만 보여 줌) | 07 nb c7, 08 nb c5 · c11, 11 nb c11 |

**② 근본 원인**: 학습자는 "사용자 ID를 어떻게 넘기는가"라는 **한 질문에 세 가지 답**을 이틀 동안 받는다. 특히 5절이 "LangChain 1.5 **표준**"이라는 제목으로 등장하면 앞의 4절을 "구식이라 버릴 것"으로 오해한다. 반대로 Unit 09에서 `config` 방식이 다시 쓰이면 혼란이 생긴다. 5절은 그 자체로 신규 개념 8개짜리 미니 강의다.

**③ 처방**
1. **(P0) 신원 주입 판정표**(08강 5절 앞)

   | 방식 | 어디서 쓰나 | 장점 | 언제 선택 | 본 과정 정본 여부 |
   | :--- | :--- | :--- | :--- | :--- |
   | `config["configurable"]["user_id"]` + `InjectedStore` | 저수준 `StateGraph` 노드 · 도구 | LangGraph 전 버전 호환 | 커스텀 그래프(Unit 09 일부) | 보조 |
   | 노드 시그니처 `(state, config, *, store)` | 커스텀 노드 | 노드 단위 동적 프롬프트 | 커스텀 그래프 | 보조 |
   | `context_schema` + `ToolRuntime[Ctx]` + `@dynamic_prompt` | `create_agent` | 타입 안전 · 불변 · IDE 자동완성 | `create_agent` 기반 앱(권장) | **정본** |

2. **(P1) 5절을 "08-08b(선택 심화) · 1h"로 분리**하거나, 최소한 2셀로 나눈다: (a) `@dataclass` + `context_schema` + `@dynamic_prompt`(임베딩 없이) → (b) 시맨틱 Store 검색 도구. 각 셀 상단에 `@dataclass(frozen=True)`와 `ToolRuntime[...]` 대괄호 문법 미니 설명(3줄)을 둔다.
3. **(P1) 단언 정정**: `alice_sem_res`의 메시지에서 `search_semantic_long_term_memory` 도구가 호출되었고 응답에 "폼롤러" 또는 "무릎"이 포함되었는지 단언한다(지금은 에이전트 결과를 검증하지 않음).
4. **(P2)** 쓰지 않는 import(`RemoveMessage`) 제거, 시드 데이터를 `data/coach_seed.json` 등으로 분리해 nb c3을 45줄 이하로 줄인다.

##### 4-9. 🟡 08-09 / 08-10 — 서브프로세스 stdio의 3중 `async with`와 인프라 코드 과다

**① 위치**

| 문제 | 위치 |
| :--- | :--- |
| `with open(os.devnull, "w") as err_sink:` → `async with stdio_client(server_params, errlog=err_sink) as (read_stream, write_stream):` → `async with ClientSession(read_stream, write_stream) as session:` **3중 중첩** + 튜플 언패킹 | `notebooks/unit-08/09_mcp_architecture_and_fastmcp_server.ipynb` nb c5, html `In [3]` L134 |
| 59줄 셀: 소켓으로 빈 포트 확보 → `subprocess.Popen` → 헬스체크 폴링 루프 → `MultiServerMCPClient(streamable_http + Bearer 헤더)` → `get_resources` → `try/finally` 종료 | nb c11, html `In [6]` L371 |
| **`Bearer care-internal-token-2026` 헤더를 서버가 검증하지 않음**(`apps/unit-08/mcp_care_server.py` 전체에 인증 코드 없음). 그런데 툴팁은 "인가된 에이전트만 접근하도록 보호합니다"라고 설명함 → **보안 오개념** | nb c11, html `data-tip`(Bearer) |
| 서버 CLI는 `--transport streamable-http`(하이픈, `mcp_care_server.py:143`), 클라이언트 설정은 `"transport": "streamable_http"`(밑줄). 같은 개념인데 표기가 달라 초보자가 오타로 오인 | nb c11 |
| (08-10) `StructuredTool.from_function(func=lambda record_id, ..., _n=name: ...)`의 **기본 인자 캡처(`_n=name`)로 늦은 바인딩을 피하는 트릭**에 설명 없음 | `10_mcp_client_and_tool_exposure_control.ipynb` nb c3 |
| (08-10) 시그니처가 세 번째로 다른 `async def audit_mcp_tool_interceptor(request, handler)`(MCP 인터셉터: `request.server_name`, `request.name`, `request.args`)와 비동기 `@wrap_model_call` | nb c11 |

**② 근본 원인**: MCP의 핵심 학습 목표는 "N×M → N+M 표준화"와 "도구 · 리소스의 자기 기술"이다. 그런데 학습 시간 상당 부분이 **프로세스 · 파이프 · 포트 · 소켓이라는 OS 인프라**(Unit 10의 영역)에 쓰인다. 3중 `async with`는 각 층이 무엇인지(자식 프로세스 생성 / 바이트 스트림 / JSON-RPC 세션) 그림 없이 보면 "주문(呪文)"이다. 검증하지 않는 Bearer 토큰은 **"헤더만 붙이면 보안이 된다"는 위험한 오개념**을 심는다.

**③ 처방**
1. **(P0) Bearer 툴팁 · 본문 정정**: "⚠️ 데모 서버는 토큰을 검증하지 않습니다. 실제 인증 미들웨어는 Unit 10(배포) · Unit 09(세션 소유권)에서 다룹니다"로 고친다. 또는 FastMCP 서버에 토큰 검사 미들웨어를 5줄 추가하고 **틀린 토큰이면 401이 나는 음성 실험**까지 보여 준다.
2. **(P1) 3중 `async with` 계층도**: nb c5 위 마크다운에 3단 상자 그림을 둔다.
   ```
   [with devnull]        서버 로그를 버릴 쓰레기통
     └[stdio_client]     자식 프로세스(python mcp_care_server.py) 실행 + stdin/stdout 파이프 2개(read, write)
         └[ClientSession] 그 파이프 위에서 JSON-RPC 대화(initialize → list_tools)
   ```
   `FASTMCP_LOG_LEVEL=ERROR`로 이미 로그를 줄였으므로 `devnull` 층은 빼고 2중으로 줄이는 것도 검토한다.
3. **(P1) nb c11 인프라를 헬퍼로 숨기기**: `langchain_lecture` 패키지에 `start_http_mcp_server(path) -> (port, proc)` 컨텍스트 매니저를 추가해 노트북에는 약 15줄만 남긴다. "🌱 서브프로세스 · 포트 원리는 Unit 10-01에서 배웁니다" 안심 박스를 단다.
4. **(P2) (08-10)** 람다 대신 `def make_dummy_tool(name, desc): ...` 팩토리 함수로 바꾸거나, "왜 `_n=name`인가(파이썬 클로저의 늦은 바인딩)" 3줄 설명을 붙인다. MCP 인터셉터 옆에는 "🗺️ 훅 지도의 `wrap_tool_call`과 같은 양파 패턴이지만 MCP 어댑터 전용 객체"라는 비교 주석을 단다.

##### 4-10. 🟡 08-11 (5절) — `Command(goto, update, graph=Command.PARENT)` 상태 조작

**① 위치**
- `notebooks/unit-08/11_subagent_delegation_and_context_isolation.ipynb` nb c11 (69줄), html `In [6]` L412, 설명은 L407-L409 한 단락.
- 핵심 줄: `Command(goto="concierge_specialist", update={"messages": runtime.state["messages"] + [transfer_msg], "active_agent": "concierge_specialist"}, graph=Command.PARENT)`
- 처음 등장하는 것: `class TravelHandoffState(MessagesState): active_agent: str`, **`create_agent` 결과(컴파일된 그래프)를 다른 `StateGraph`의 노드로 넣기**(`add_node("triage_front", triage_front_agent)`), `ToolRuntime`의 `.state` · `.tool_call_id`, `Command` 객체, `graph=Command.PARENT`.
- `@tool` 서브에이전트 위임(nb c7)은 **03b nb c9에서 이미 한 번 썼는데 이를 언급하지 않는다.**

**② 근본 원인**: 학습자가 처음으로 **"그래프 안의 그래프"**를 만난다. 그리고 도구가 **자기가 속한 서브그래프 밖으로 점프**하라고 지시하는 장면을 한 셀에서 동시에 본다. `runtime.state["messages"] + [transfer_msg]`는 "왜 기존 메시지를 전부 다시 넣는가? 중복되지 않나?"라는 질문을 반드시 낳는다. 답(① 서브에이전트 내부에서 생긴 `tool_calls` AIMessage가 부모 상태에도 있어야 `ToolMessage` 짝이 맞는다 ② `add_messages` 리듀서가 같은 `id`를 중복 추가하지 않는다)이 없으면 **01강에서 배운 짝 맞추기 규약과 06강의 리듀서 개념이 연결되지 않는다.** html L497의 "ToolMessage 없이 Command만 반환하면 프로토콜 오류"는 정답의 절반이다.

**③ 처방**
1. **(P0) 부모 · 자식 그래프 다이어그램**: `handoff_app(부모 StateGraph)` 안에 `triage_front(create_agent 서브그래프)` · `concierge_specialist(create_agent 서브그래프)` 상자 2개를 그리고, `Command.PARENT` 화살표가 **서브그래프 경계를 뚫고 부모 레벨의 형제 노드로** 가는 모습을 보여 준다.
2. **(P0) "왜 메시지를 통째로 넘기나" 해설 박스**: 위 ①②를 01강(짝 규약) · 06강(`add_messages`와 `RemoveMessage`의 id 기반 동작)과 연결해 설명한다.
3. **(P1)** nb c7 앞에 "↩️ 03b ④(nb c9)의 `delegate_*_worker`가 바로 이 패턴이었습니다. 오늘은 그 효과(컨텍스트 격리)를 숫자로 증명합니다" 문장을 추가한다.
4. **(P2)** `@tool` 위임(백그라운드 조사 → 결과만 반환) vs `Command.PARENT` 핸드오프(마이크 자체를 넘김) 비교 표를 둔다: 제어권 · 메시지 가시성 · 상태 공유 · 사용 시점.

##### 4-11. 🟡 08-13 ~ 08-16 — 거버넌스 4연타의 고원(plateau)과 벽 같은 셀

###### 08-13 HITL (7.5 · 12h · 코드 501줄)

**① 위치**
- nb c7 (**125줄**, html `In [4]` L320): 결정 ③ `reject`(출석부 SQL 시뮬레이터 + 정규식 `LIMIT` 파싱 + `allowed_decisions` 제한 + 2단계 재개)와 결정 ④ `respond`(`global ASK_USER_BODY_RUNS`)가 **한 셀**에 있다.
- nb c9 (**119줄**, html `In [5]` L470): 다중 도구 1:1 순서 매핑 + `InterruptOnConfig(allowed_decisions=..., when=lambda req: req.tool_call["args"]["amount_krw"] > 50000)`가 한 셀에 있다.
- `edit` 결정의 `resume` 페이로드 중첩이 6단계다: `Command(resume={"decisions": [{"type": "edit", "edited_action": {"name": ..., "args": {...}}}]})` (nb c5).
- **설명과 코드 불일치**: nb c4 제목과 html L224 · L239는 "`wrap_tool_call` 안내문 검증 / 자동 노트 삽입"이라고 하는데, 노트북 코드는 `wrap_tool_call`을 쓰지 않는다. `"Note: a human reviewer replaced this tool call"` 문자열은 `HumanInTheLoopMiddleware` 내부가 만든다. 학습자는 03강의 `@wrap_tool_call`을 어디서 썼는지 찾아 헤매게 된다.
- 저수준 `interrupt()`(nb c11, "심화 15%")의 "노드 재실행 규칙"은 훌륭한 실증이다.

**② 근본 원인**: 12h라서 시간당 밀도(41.75줄/h)는 적정하다. 병목은 **셀 단위 과밀**이다. 125줄 셀은 실행 결과가 길어서 어느 `assert`가 어느 결정에 속하는지 추적하기 어렵다. `resume` 페이로드는 매번 손으로 쓰기에는 오타가 나기 쉬운 깊이다.

**③ 처방**
1. **(P0)** nb c7 → (a) SQL 시뮬레이터 도구 정의 (b) `reject` 1차 · 2차 재개 (c) `respond`. nb c9 → (a) 1:1 매핑 (b) `when` 정책.
2. **(P0) `resume` 페이로드 치트시트 표**: 4대 결정별 최소 JSON을 한 표에 정리한다. 헬퍼 `decide("approve")`, `decide("edit", name=..., args=...)` 같은 함수를 제공해 노트북 본문의 중첩 깊이를 줄인다.
3. **(P1)** "`wrap_tool_call` 자동 노트" 표현을 "HITL 미들웨어가 자동으로 붙이는 검토자 노트"로 정정한다(html L224 · L239, nb c4).

###### 08-14 보안 (7.5 · **4h** · 코드 325줄 → 81줄/h)

**① 위치**
- nb c9 (95줄, html `In [5]` L372): `@before_agent(can_jump_to=["end"])` · `@after_agent(can_jump_to=["end"])` **첫 등장**, `AgentState`, `dict[str, Any] | None`, 미들웨어 5개 체이닝, 시나리오 3개.
- **모순**: nb c7의 `SESSION_GUARD = {"tainted": ..., "write_authorized": ..., ...}`는 **모듈 전역 가변 dict로 세션 상태를 추적**한다. 그런데 바로 전 08-08 html L484는 "전역 파이썬 변수에 현재 회원을 저장하면 동시 요청 시 대형 사고"라고 경고했다. 학습자는 "보안 강의에서 보안 안티패턴을 쓴다"는 모순을 마주한다.
- `write_authorized`가 **어디서도 `True`가 되지 않아** 정상 송금 경로를 한 번도 보여 주지 않는다. 그래서 "3중 게이트"가 그냥 "항상 거부하는 도구"와 구분되지 않는다.
- 인젝션 정화기를 nb c3에서 다시 구현했다(08-02는 `post_mid_db.sanitize_untrusted_data`를 썼음, `post_mid_db.py:301-309`). 같은 기능의 구현이 두 개가 되었다.

**③ 처방**
1. **(P0)** `SESSION_GUARD` 옆에 "⚠️ 교육용 단일 세션 단순화. 실서비스에서는 `context_schema`(08-08) 또는 에이전트 상태에 넣어야 합니다" 경고를 단다. 더 좋은 방법은 `AgentState`를 확장해 `tainted: bool`을 상태로 옮기는 것이다(14강 주제인 미들웨어와도 맞음).
2. **(P1)** 정상 경로 시연: 오염되지 않은 `APP-1001` + `write_authorized=True` + 납부액 이하 금액 → 송금 성공. 이 장면이 있어야 게이트 3개가 각각 무엇을 막는지 대비된다.
3. **(P1)** nb c9 → (a) 훅 2종 정의(훅 지도 ①⑥ 앵커) (b) 스택 조립 (c) 시나리오 A · B · C. 시수는 6h로 늘린다(옵션 A의 시수 재배분과 함께).
4. **(P2)** 정화기는 `post_mid_db.sanitize_untrusted_data`를 import하고, 정규식 목록을 출력해 "08-02에서 쓴 바로 그 함수"임을 연결한다.

###### 08-15 GEV (7.5 · **4h** · 코드 351줄 → 88줄/h)

**① 위치**
- nb c7 (114줄, html `In [4]` L321): `GEVState` 7필드, `generator_node`의 **첫 시도 하드코딩**(`if attempt_no == 1 and not state["feedback_history"]: flawed_initial = {...}`), 조건부 간선의 **중첩 삼항 람다**(`lambda s: ("independent_evaluator" if s["contract_passed"] else ("generator" if s["attempts"] < MAX else END))`).
- nb c5: 평가자 시스템 프롬프트에 **정답 수치가 그대로 들어 있다**(`total_krw=250000, per_person_krw=25000 ... 이면 반드시 passed=True`). "독립 평가자"가 사실상 정답지를 들고 채점하는 구조라서 **평가자의 일반화 능력을 보여 주지 못한다**(§7-1).
- 실습 nb c11은 `feedback_history=["초기 생성부터 ..."]`를 넣어 하드코딩된 불량 첫 시도를 우회한다. 이 우회 의도가 설명되지 않는다.
- Field 제약 6종(`pattern`, `ge`, `le`, `gt`, `min_length`, `Literal`)과 `@model_validator(mode="after")`, `ValidationError.errors()`의 `loc` 조립이 한꺼번에 나온다(nb c3, 92줄).

**③ 처방**
1. **(P0) 연출 공개 + 정답 누출 제거**: generator 첫 시도가 의도된 불량 초안이라는 사실을 마크다운과 HTML(L301-L305)에 명시한다. 평가자 프롬프트에서 구체 수치를 빼고 회칙 원문(`CLUB_BYLAWS_REFERENCE`)만으로 판정하게 한다. 수치 검증은 이미 결정론적 검증기가 하므로 평가자는 **의미 모순**만 보면 된다(설계 의도와도 일치).
2. **(P1)** `GEVState`에 `force_flawed_first: bool` 필드를 추가해 실습 우회 트릭을 명시적 스위치로 바꾼다.
3. **(P1)** 중첩 삼항 람다를 06강처럼 이름 있는 라우팅 함수 `route_after_verifier(state) -> Literal[...]`로 바꾼다.
4. **(P2)** 옵션 A 채택 시 "방식 2: 03b ⑤ `@after_model` 판"을 붙여 6h로 확장한다.

###### 08-16 Trajectory (8.0 · 8h · **188줄 셀**)

**① 위치**
- nb c5 (**188줄 · 과정 최대 셀**, html `In [3]` L204): `run_case_a/b/c/d` 함수 4개가 **거의 같은 30~50줄 블록의 복붙**이다(가짜 모델 대본 · `create_agent` · `invoke` · `resume`). 차이는 대본 내용, HITL 유무, 버그 플래그 3가지뿐이다.
- nb c1: `class FakeChatModelWithTools(GenericFakeChatModel): def bind_tools(self, tools, **kwargs): return self`. **※ 과제 지시문은 "커스텀 `BaseChatModel` 서브클래싱"이라고 적었지만, 실제 코드는 `GenericFakeChatModel`을 상속하고 `bind_tools`만 3줄로 덮어쓴다.** 구현 부담은 예상보다 작다. 다만 **"왜 `bind_tools`를 덮어써야 하는가"(`create_agent`가 내부에서 `bind_tools`를 부르는데 `GenericFakeChatModel`은 이를 지원하지 않음)에 대한 설명이 HTML 툴팁 · 본문 어디에도 없다.** 툴팁 검색 결과 `bind_tools` · `GenericFakeChatModel` · `default_factory` · `iter(` 모두 0건이다.
- `@dataclass` + `field(default_factory=dict)`(가변 기본값 함정)에 설명이 없다. 도구 팩토리 `build_ledger_tools(target_ledger, *, simulate_double_deduct_bug=False)` 안의 `@tool` 클로저도 마찬가지다.
- 대본의 `tool_calls` 딕셔너리에 `"type": "tool_call"` 키가 필요하다는 점도 설명이 없다.
- html L416 "reject 재개 후 ... → **유일한 PASS!**"는 성적표(nb c7)에서 Case D(approve)가 PASS인 것과 충돌하는 표현이다.

**③ 처방**
1. **(P0) nb c5 데이터 기반 리팩터링(188줄 → 약 60줄)**:
   ```python
   def scripted(*steps):   # steps: ("call", name, args) | ("say", text)
       ...
   CASES = {
     "A": dict(script=[("call","settle_group_deposit",{...150000}), ("say", POLITE)], hitl=True,  bug=False),
     "B": dict(script=[("call","get_group_order",{...}), ("call","settle_group_deposit",{...180000}), ("say",POLITE)], hitl=True, bug=True),
     "C": dict(..., hitl=False, bug=False),
     "D": dict(..., hitl=True,  bug=False),
   }
   def run_case(ledger, script, hitl, bug, decision="approve"): ...
   ```
   이렇게 하면 **4개 시나리오의 차이가 표처럼 한눈에 보인다.** 지금은 차이를 찾으려면 188줄을 대조해야 한다.
2. **(P0) 가짜 모델 해설 박스**: "`create_agent`는 모델에 `bind_tools(tools)`를 호출합니다 → `GenericFakeChatModel`은 이 메서드를 지원하지 않으므로 자기 자신을 그대로 돌려주도록 덮어씁니다 → 대본(`iter([...])`)의 `AIMessage`가 순서대로 반환됩니다 → API 비용 $0, 결과 100% 결정론적." 그리고 Unit 10B-03(결정론적 테스팅)으로 가는 전방 링크를 단다.
3. **(P1)** `@dataclass` · `field(default_factory=...)` 3줄 프라이머("리스트 · 딕셔너리 기본값은 반드시 `default_factory`로").
4. **(P2)** html L416 문구를 "approve · reject 두 결정 모두 규정 준수 PASS"로 정정한다.

---


### 3-9. Unit 09 · 영속 메모리·FastAPI·스트리밍 웹 UI (69~73일차 · 40h)

**요약**: 강의 9편 · 평균 **6.33** · 최고 8.5 (09-04) · S 1건 (09-07(+3.0)) · M 1건 (09-03(+1.5))

#### 3-9-1. 강의별 전수 표

| 강의 ID | 제목 | 체감 난이도 | 샤드 Δ | 정규화 Δ | 판정 | 최대 셀 / 총 코드 | 신규 개념 | 핵심 병목 요약 |
|---|---|---|---|---|---|---|---|---|
| **09-00** | 영속 메모리 · FastAPI · 스트리밍 웹 UI 한눈에 보기 (index) | 4.0 | −2.0 (U08-16 추정 대비) | (인덱스) |  | 9 / 20 | 8 | `@app.post`·`Depends`·`StreamingResponse`를 미리보기로 노출하나 해설 없음. **L203 "로컬 PostgreSQL 16 컨테이너"** — Docker는 U10-02/03에서 처음 학습 |
| **09-01** | `pgvector` 이관과 Chroma 기준선 대조 | 5.5 | +1.5 | −2.5 (vs 08-16) |  | 59 / 173 | 9 | `CREATE TABLE`+`HNSW`+`executemany`+`pg_indexes` 카탈로그를 한 셀(L144, 59줄)에. `vector_cosine_ops`↔`<=>` 짝, `::vector` 캐스팅 — U03 Chroma·U07 SQL 위라 비교적 매끄러움 |
| **09-02** | `PostgresSaver`·`PostgresStore` 영속 전환 | 6.0 | +0.5 | +0.5 |  | 53 / 157 (nb 숨김 105) | 8 | 숨김 `nb[1]` 105줄: `search_path` URI 옵션 `quote()`, `DROP SCHEMA ... CASCADE` f-string, `InjectedStore`+`RunnableConfig` 도구 시그니처. "프로세스 1/2"가 실제로는 같은 커널의 `with` 블록이라는 점 미설명 |
| **09-03** | FastAPI 비동기 `lifespan`과 Pydantic 계약 | **7.5** ★ | **+1.5** | +1.5 | **M** | 31 / 109 (nb 34) | 12~15 | **FastAPI 첫 강의인데** 라우트 데코레이터·경로/바디 파라미터·`uvicorn` 실행·`/docs`·HTTP 상태코드 기초 없이 `@asynccontextmanager` lifespan + `app.state` + `ASGITransport` + `asyncio.gather` + Jupyter 최상위 `await`로 시작. `importlib.util.spec_from_file_location` 동적 로더 무해설. `ChatStreamRequest`의 `Field(...)` 정의는 화면에 없고 `model_json_schema()` 추출만 |
| **09-04** | 에이전트 SSE 스트리밍 · 표준 HITL `/resume` | **8.5** ★ | +1.0 | +1.0 |  | **107** / 313 | 14 | **"SSE 강의"에 SSE 생산 코드 0회**(`yield`·`event_generator`·`StreamingResponse` 0회). 107줄 셀(L307)에 4개 시나리오(edit 400 / 동시 2회 `[200,409]` / notice edit 200 / reject) 혼재. 3중 동시성 방어(`asyncio.Lock` → `pg_try_advisory_lock(hashtext)` → `FOR UPDATE`)는 산문 2회 언급뿐 |
| **09-05** | 세션 인증과 `thread_id` 소유권 가드 | 6.0 | −2.5 | −2.5 |  | 73 / 156 | 7 | IDOR·401/403/404 표가 명료. 단 `Depends(require_user_session)`와 `Header(alias=...)` 코드는 미노출. L121 73줄 셀에 4단 매트릭스 일괄 |
| **09-06** | 웹 프론트엔드 기초: HTML·CSS·JS 이벤트 | 4.5 ☆ | −1.5 | −1.5 | Q 숨은 부채(JS 0줄) | 39 / 136 | 8 | **제목과 달리 JS/CSS 코드 블록 0개**(5개 전부 Python: `HTMLParser` 서브클래스, dict 불변 갱신, `html.escape`). `document.`·`getElementById`·`const` 0회. 쉬워 보이지만 07·08·12-12 절벽의 근원 |
| **09-07** | 브라우저 `fetch` + `ReadableStream` SSE 파서 | **7.5** ★ | **+3.0** | +3.0 | **S** | 75 / 184 | 13 | JS는 Python이 출력한 `index.html` L236–248/261–271 발췌로만(구조분해·템플릿 리터럴·화살표 함수·`while(true)` 무해설). 바이트 단위 UTF-8(`0xed 0x99 0x98`) + 증분 디코더 + `\n\n` 프레임 버퍼. **SSE 생산자(`yield f"data:..."`)가 처음 등장하는 곳이 이 "프론트엔드" 강의**(L244, 75줄) |
| **09-08** | 통합: HITL 동적 카드 · F5 복원 · 종단 검증 | **7.5** ★ | 0 (누적 과부하) | 0 |  | 77 / 177 (nb 숨김 **139**) | 9 | 숨김 `nb[5]` 139줄 `CareWebConsoleDriver`(JS 콘솔의 Python 미러). JS는 2조각 발췌. `Object.freeze`의 *왜*(스레드 전환 중 stale 참조) 미설명. 실제 브라우저+uvicorn은 **마지막 미션 한 줄**(L335)로만 |
| **09-09** | 최종 프로젝트 프론트엔드 범위 · 보일러플레이트 | 4.0 | −3.5 | −3.5 |  | 37 / 174 | 5 | 계획형 강의. **L319 "프레임워크 학습 자체를 목표로 삼지 말라"** — 12-12와 정면 충돌 |

#### 3-9-2. 곡선 형태

09-06(4.5)은 **숨은 부채**(JS 0줄)이고 09-07에서 +3.0으로 폭발합니다. 09-03/04는 Hello World 없는 FastAPI와 SSE 생산자 0줄입니다. `care_agent_api.py` 1,413줄에 대한 읽기 지도가 없습니다.

#### 3-9-3. 절벽 해부 (원문 보존 · 출처: 샤드 4 §3 (3.1~3.18))

> 아래 블록은 샤드 원문입니다. 블록 안의 `§`·`C`·`처방 N` 번호는 해당 샤드의 내부 번호이고, 나머지 절은 부록 D에 있습니다.

#### 3. 난이도 절벽 상세 분석과 완화 처방

> 각 항목: **위치(경로·줄·셀)** → **왜 학생이 막히는가** → **완화 처방(즉시 실행 가능)**

##### 3.1 [09-03] FastAPI를 "테스트 하네스"로 처음 만나는 문제

- **위치**
  - `web/post-mid/unit-09/03-fastapi-async-lifespan-and-pydantic-contracts.html:94` (CODE#1, 31줄, nb[3]) — `traced_lifespan` + `ASGITransport` + `asyncio.gather` 동시 도입
  - `notebooks/unit-09/03_fastapi_async_lifespan_and_pydantic_contracts.ipynb` nb[1](34줄, HTML 미노출) — `importlib.util.spec_from_file_location`로 `care_agent_api.py` 동적 로드
  - 선수 노출 확인: 전반부·U07·U08 HTML 전체에서 `@app.` 0회, `uvicorn` 0회, HTTP `422` 0회. U07-06에 "FastAPI lifespan" **언급**과 `@asynccontextmanager get_db_conn`만 존재.
- **왜 막히는가**
  1. 학생은 "라우트 함수가 HTTP 요청에 매핑된다"는 모델조차 없는 상태에서 *앱 수명주기*와 *인메모리 HTTP 클라이언트*를 동시에 배웁니다. `base_url="http://test"`가 왜 가짜 주소여도 동작하는지 설명이 없습니다.
  2. `async with ...: yield` → 이 `yield`는 **전반부에서 한 번도 가르치지 않은 제너레이터 문법**(`yield` 전반부 0회)입니다.
  3. 4개 노트북(03·04·05·08)과 10-06·10-07에서 똑같은 `load_care_api` 보일러플레이트가 6회 복붙되지만, 하이픈이 든 경로(`apps/unit-09`) 때문에 일반 `import`가 안 된다는 이유는 10-06 주석 한 줄에만 있습니다.
  4. `ChatStreamRequest`의 `Field(..., min_length=3, max_length=64)` 정의(앱 L635–640)를 보여 주지 않고 JSON Schema 추출 결과만 보여 주므로 "422가 어디서 오는지"의 인과가 끊깁니다.
- **완화 처방**
  - **브리지 미니 예제 "FastAPI 0→1 (40분)"를 03강 맨 앞에 삽입** (아래 12줄 + 실제 터미널 실행):
    ```python
    # step0_hello.py — uv run uvicorn step0_hello:app --reload 후 브라우저에서 /docs 열기
    from fastapi import FastAPI
    from pydantic import BaseModel, Field
    app = FastAPI()
    class Ask(BaseModel):
        message: str = Field(min_length=1, max_length=20)
    @app.get("/health")
    def health(): return {"ok": True}
    @app.post("/ask/{thread_id}")
    def ask(thread_id: str, body: Ask): return {"thread": thread_id, "echo": body.message}
    ```
    → `/docs` Swagger에서 빈 문자열을 보내 **422를 눈으로 확인**한 뒤에야 `ASGITransport` 버전을 "같은 요청을 포트 없이 보내는 테스트용 방법"으로 소개.
  - 현재 CODE#1을 **3셀로 분할**: ① lifespan만(풀 열기/닫기 이벤트 기록), ② 라우트 1개 + `ASGITransport` 단건 요청, ③ `asyncio.gather` 5건.
  - `yield` 해설 박스 추가: "`yield` 이전 = 아침 개점, 이후 = 폐점" 비유는 이미 있으므로, **일반 함수 제너레이터 3줄 예시**(`def gen(): yield 1; yield 2`)를 함께 제시.
  - `load_care_api`를 `langchain_lecture` 패키지 헬퍼(`load_course_app("unit-09")`)로 승격하고 1회만 설명.

##### 3.2 [09-04] "SSE 강의"에 SSE 생산 코드가 없다 + 107줄 시나리오 셀

- **위치**
  - `web/post-mid/unit-09/04-sse-streaming-and-hitl-resume-endpoints.html:307` (CODE#4, **107줄**, nb[7]) — 4개 시나리오 일괄
  - 같은 파일 L240(57줄, nb[5]), L167(54줄, nb[3]), L432(54줄, nb[9])
  - grep 결과: 09-04 HTML에서 `yield` 0회, `event_generator` 0회, `StreamingResponse` 0회, `advisory` 2회(산문), `FOR UPDATE` 2회(산문)
  - 실제 구현 위치: `apps/unit-09/care_agent_api.py:1207–1306`(`chat_stream`, 약 100줄, 중첩 비동기 제너레이터·6개 `yield` 지점·최대 6단 들여쓰기), `:1309–1413`(`resume_pending_action`, 약 105줄, `asyncio.Lock` → `pg_try_advisory_lock(hashtext(%s))` → `try/finally pg_advisory_unlock`), `:859`(`execute_refund_ticket` 내부 `SELECT ... FOR UPDATE`)
- **왜 막히는가**
  1. 학생은 SSE 이벤트를 **소비**하는 `collect_sse_events`(L167)만 보고, 서버가 `yield f"data: {json}\n\n"`으로 **생산**하는 방법은 보지 못합니다. 생산자 코드는 3강 뒤 **프론트엔드 강의(09-07 L244)** 에서 처음 등장합니다 → 순서 역전.
  2. `[200, 409]`라는 결과는 보지만 *어느 층이 막았는지*(인메모리 락? 어드바이저리 락? 행 잠금?) 분리 실험이 없어 "3중 방어"가 블랙박스입니다.
  3. `astream(stream_mode=["messages","updates"])`가 `(mode, chunk)` 튜플을 내고, `messages` 모드에서 `tool_call_chunks`를 걸러야 하는 이유는 pitfall 문장 한 줄뿐입니다.
  4. 107줄 셀 하나가 실패하면 네 시나리오 중 어디서 깨졌는지 학생이 디버깅할 수 없습니다.
- **완화 처방**
  - **"SSE 생산자 12줄" 브리지를 04강 1절에 이동**(현재 09-07 `mini_sse_app`의 핵심을 앞당김):
    ```python
    @app.post("/demo/stream")
    async def demo_stream():
        async def gen():
            for word in ["환불", "규정", "안내"]:
                yield f"data: {json.dumps({'type':'token','text':word}, ensure_ascii=False)}\n\n"
            yield 'data: {"type":"done"}\n\n'
        return StreamingResponse(gen(), media_type="text/event-stream")
    ```
    → 그다음 `care_agent_api.py:1255–1306`의 `event_generator`를 **"위 12줄 + astream 루프 + 마스킹"** 으로 주석 달아 보여 줌.
  - **CODE#4(107줄)를 4셀로 분할**: ① edit 금지 400, ② 동시 2회 `[200,409]`, ③ notice edit 200, ④ reject + DB 교차 검증. 각 셀 끝에 해당 시나리오 `assert`만.
  - **"3중 락 분해 실험" 셀 신설**: `app.state.thread_locks`를 비활성화(monkeypatch)했을 때도 `pg_try_advisory_lock`이 409를 내는지, 둘 다 끈 상태에서 `FOR UPDATE`만으로 티켓이 1건으로 유지되는지 단계별로 관찰 → 각 층의 역할을 실측.
  - `stream_mode` 튜플 구조를 5줄짜리 `print(mode, type(chunk))` 관찰 셀로 먼저 보여 주기.

##### 3.3 [`care_agent_api.py` 1,413줄] 단계별 해부·경량화 가이드

- **문제**: 09-03~09-09, 10-06/07, 11-06이 모두 이 파일에 의존하지만, 어느 강의도 파일을 **위에서 아래로 읽는 지도**를 주지 않습니다. 09-09는 "1,413줄을 출발점 삼아 이틀 안에"라고 권하지만, 이 중 약 350줄(L286–634)은 오프라인용 `DeterministicCareChatModel` 규칙 엔진이고, 레거시 라우트 중복 데코레이터(`/threads/...`, `include_in_schema=False`)가 잡음을 더합니다.
- **처방 ① — "읽기 지도(Reading Map)" 표를 09-04 서두에 고정 배치**

| 구간 (줄) | 역할 | 읽는 시점 | 1회차 읽기 권장 |
|---|---|---|---|
| L1–82 | 임포트·상수 | 03강 | 훑기 |
| L83–92 | `get_scoped_postgres_uri` | 02강 복습 | 읽기 |
| L93–285 | PII 마스킹·오프라인 매뉴얼 검색·pgvector 테이블 보장 | 01·04강 | 훑기 |
| **L286–634** | `DeterministicCareChatModel` (오프라인 $0 모델) | 10B-03 이후 | **건너뛰기** (블랙박스 OK) |
| **L635–646** | `ChatStreamRequest`·`ResumeDecisionRequest` | **03강** | **정독** |
| **L648–691** | `require_user_session`·`verify_thread_ownership` | **05강** | **정독** |
| L693–997 | `_build_care_agent` (4개 `@tool` + HITL 미들웨어), L859 `FOR UPDATE` | 04강 | 도구 1개(`execute_refund_ticket`)만 정독 |
| L998–1124 | 설정·락·인터럽트 추출·decisions 검증 헬퍼 | 04강 | `_normalize_and_validate_decisions`만 |
| **L1126–1157** | `lifespan` | **03강** | **정독** |
| L1160–1205 | `/health`, `/`, `/state` | 05·08강 | 읽기 |
| **L1207–1306** | `chat_stream` + `event_generator` | **04강** | **정독(주석판 제공)** |
| **L1309–1413** | `resume_pending_action` (3중 락) | **04강** | **정독(주석판 제공)** |

- **처방 ② — "Lite 판" 병행 제공**: `apps/unit-09/care_agent_api_lite.py`(약 250줄 목표)를 신설해 ① 결정론 모델을 별도 모듈로 분리(`from care_fakes import DeterministicCareChatModel`), ② 레거시 별칭 라우트 제거, ③ 도구 4개 → 2개(`get_order_detail`, `execute_refund_ticket`)로 축소. 03~05강 실습은 Lite로, 09-08 종단 검증만 Full로.
- **처방 ③ — `chat_stream`의 6단 중첩을 강의용으로 평탄화**: `def _sse(evt: dict) -> str` 헬퍼 1개와 `_handle_updates_chunk()` 분리만으로 최대 들여쓰기를 6→3단으로 줄인 "교재판 발췌"를 HTML에 게재.

##### 3.4 [09-06 → 09-07 → 09-08] JS 없는 프론트엔드 교육 → 바이트 디코딩 → Python 미러 드라이버

- **위치**
  - `web/post-mid/unit-09/06-web-dom-events-and-state-rendering.html:23` 제목 "HTML · CSS · JavaScript 이벤트" — 본문 코드 블록 5개 전부 `Python ·` 캡션(L41, L102, L134, L167, L202). `const`·`document.`·`getElementById` 0회.
  - `web/post-mid/unit-09/07-fetch-sse-stream-reader-and-error-ui.html:80` — JS는 Python이 `index.html` L236–248/261–271을 **출력한 텍스트**로만 등장. L169(39줄) `BrowserStyleSSEReader`, L244(75줄) `mini_sse_app`.
  - `web/post-mid/unit-09/08-hitl-approval-card-and-end-to-end-ui.html:125`(73줄), `:238`(77줄), 숨김 `nb[5]` 139줄 `CareWebConsoleDriver`, `:335` uvicorn 실행 미션 한 줄.
  - 실제 JS: `apps/unit-09/static/index.html` L64–351(함수 8개: `showError` L80, `renderInterruptCard` L102, `Object.freeze` L114, `sendChat` L205, `submitResumeDecisions` L274, `restoreThreadState` L316, 리스너 L347–350).
- **왜 막히는가**
  1. 06강은 "JS를 배운다"는 기대를 주지만 실제로는 Python만 다루므로 **난이도가 4.5로 내려가 보이는 착시**가 생깁니다. 학생은 `addEventListener`·`textContent`를 *읽어 본* 적만 있고 *실행해 본* 적이 없습니다.
  2. 07강은 곧바로 `const { value, done } = await reader.read()`(구조분해·`await`·`while(true)`·화살표 함수 `.catch(() => {})`)를 해설 없이 출력합니다. 동시에 UTF-8 3바이트 문자와 증분 디코더라는 *네트워크 하위 계층* 개념을 다룹니다 → **언어 문법 + 바이트 인코딩 + 프레이밍** 3중 신규 부하.
  3. 08강은 JS 콘솔의 동작을 **139줄 Python 클래스로 재구현**해 검증합니다. 학생은 "JS를 배우는데 왜 Python 클래스를 읽는가"라는 이중 언어 부하에 빠지고, 정작 실제 브라우저는 마지막 미션에서만 엽니다.
  4. `Object.freeze`가 막는 실제 버그(스레드 전환 중 `activeInterrupt.thread_id`가 다른 스레드 값으로 덮이는 race)를 재현하지 않아 "불변 고정"이 주문처럼 들립니다.
- **완화 처방**
  - **06강을 "실제 JS 30분 랩"으로 교체(Python 셀 2개는 유지)**: `apps/unit-09/static/lab06.html`(약 40줄) 신설 → 브라우저 DevTools 콘솔에서 직접:
    ```html
    <button id="btn" type="button">승인</button><div id="out"></div>
    <script>
      const tickets = [{ id: "ORD-1001", title: "반품", status: "PENDING" }];
      document.getElementById("btn").addEventListener("click", () => {
        const next = tickets.map(t => t.id === "ORD-1001" ? { ...t, status: "APPROVED" } : t);
        document.getElementById("out").textContent = JSON.stringify(next);
      });
    </script>
    ```
    → Python `{**item, ...}`와 JS `{ ...t, ... }`를 **나란히 대조**(이미 06강에 Python판이 있으므로 비용 최소).
  - **07강 앞에 "JS 문법 10개 카드"** (`const/let`, 화살표 함수, 템플릿 리터럴, 구조분해, `async/await`, `try/catch/finally`, `fetch`, `resp.ok`, `JSON.parse`, `.catch(()=>{})`) — 각 1줄 예시 + Python 대응.
  - **07강 바이트 디코딩 분리**: UTF-8 멀티바이트 개념(L135) → `TextDecoder({stream:true})` JS 3줄 → Python 미러는 "선택 심화"로 강등.
  - **08강**: 139줄 `CareWebConsoleDriver`를 숨김에서 꺼내되 **"이 메서드 ↔ index.html 함수" 1:1 대응표**(예: `click_send` ↔ `sendChat` L205, `restore_thread_state` ↔ `restoreThreadState` L316)를 붙이고, uvicorn + 실제 브라우저 실습을 **강의 중간(2절)** 으로 끌어올림. `Object.freeze` 미적용 버전에서 스레드를 바꾸며 승인했을 때 잘못된 스레드로 `/resume`이 나가는 장면을 재현하는 "버그 재현 셀" 추가.


### 3-10. Unit 10 · 컨테이너·AWS·CI/CD (74~79일차 · 48h)

**요약**: 강의 8편 · 평균 **6.19** · 최고 9.0 (10-04) · S 1건 (10-04(+4.0)) · M 1건 (10-06(+1.5))

#### 3-10-1. 강의별 전수 표

| 강의 ID | 제목 | 체감 난이도 | 샤드 Δ | 정규화 Δ | 판정 | 최대 셀 / 총 코드 | 신규 개념 | 핵심 병목 요약 |
|---|---|---|---|---|---|---|---|---|
| **10-00** | 로컬 풀스택에서 컨테이너·AWS·CI/CD로 (index) | 4.0 | 0 | (인덱스) |  | 12 / 12 | 6 | "비전공자도 막힘없이" 약속. 쉘 기초(`cd`·`ls`·파이프·`sudo`) 단원은 없음 |
| **10-01** | 리눅스·네트워크·환경변수 기초 체력 | 5.0 | +1.0 | +1.0 (vs 09-09) |  | 46 / 154 | 8 | 8진 권한 비트(`mode & 0o077`), `subprocess` env 격리, raw socket(`bind(("127.0.0.1",0))`). 실제 쉘 명령(`ls -l`, `ps`, `lsof`, `curl`)은 실행하지 않음 |
| **10-02** | 레이어 캐시·`uv.lock`·보안 Dockerfile | 6.0 | +1.0 | +1.0 |  | 76 / 212 | 10 | **Dockerfile 원문 미노출**(`FROM python` 0회) — Python 파서 출력 표만. L321 76줄 `.dockerignore` fnmatch 엔진, L136 57줄 SHA-256 연쇄 캐시 시뮬레이터. PID 1/SIGTERM 설명은 우수 |
| **10-03** | Compose · 내부 DNS · 볼륨 · Healthcheck | 5.0 | −1.0 | −1.0 |  | 33 / 108 | 8 | `${VAR:-}`/`${VAR:?}`/`$$` 이스케이프, `service_healthy`. 시뮬레이터는 사소한 if/else. `docker compose up` 실제 출력 없음 |
| **10-04** | 컨테이너 재시작·장애 대비 백업·복원 드릴 | **9.0** ★★ | **+4.0** | +4.0 | **S** | **159** / 375 | **15** | L47 159줄 단일 셀: 임포트 + URI 헬퍼 + **커스텀 `BaseChatModel`** + 중첩 `@tool` 팩토리(`FOR UPDATE`·`RETURNING`·`conn.transaction()`) + 시딩 + HITL 정지. L222 82줄 재귀 지문 함수, `REPEATABLE READ READ ONLY` + `cursor.copy("COPY ... TO STDOUT (FORMAT BINARY)")`, `TRUNCATE ... RESTART IDENTITY`, `setval(pg_get_serial_sequence)`. `pg_dump`/`pg_restore`는 **문자열 상수로 출력만** |
| **10-05** | IAM · 보안 그룹 · Budgets | 5.0 | −4.0 | −4.0 |  | 62 / 177 | 9 | JSON 정책 감사. ARN·CIDR `/0` vs `/32`·Stateful SG·ACTUAL vs FORECASTED 설명 양호. 콘솔 실습 화면 없음 |
| **10-06** | EC2 배포 · Nginx 리버스 프록시 · 런북 | 6.5 ★ | +1.5 | +1.5 | **M** | 60 / 175 | 10 | EC2 생성·키페어·SSH·`apt install nginx docker`·`sites-available` 심볼릭 링크·TLS 절차 **부재**. L290 60줄 셀에 `shutil.which` + **저자 로컬 경로 하드코딩**(HTML L293 `/Users/mhso/.docker/bin/docker`) + `docker compose config` + 롤백 시뮬레이션 |
| **10-07** | `pytest` 비동기 API · HITL · 동시성 스모크 스위트 | 7.0 ★ | +0.5 | +0.5 |  | 90 / 222 | 9 | **8시간 pytest 강의에 pytest 문법 0줄**. AST로 함수명 추출 → 노트북에서 시나리오 재연(L213 90줄) → `subprocess`로 `pytest -v`. 557줄 테스트 파일의 145줄짜리 테스트 함수(L155–299)는 끝까지 미노출 |
| **10-08** | GitHub Actions CI/CD와 배포 차단 | 6.0 | −1.0 | −1.0 |  | 43 / 119 | 8 | **워크플로 YAML 원문 미노출**(`runs-on`/`steps:` 0회). PyYAML `on:`→`True` 함정 같은 메타 잡음. `run_deploy_gate.py`(547줄) 블랙박스 |

#### 3-10-2. 곡선 형태

**시뮬레이션 세금**(Dockerfile·compose·workflow 원문 미노출, Python 파서로 대신 가르침)과 **10-04 단일 첨탑(+4.0, 과정 최대 점프)**이 특징입니다. 10-07은 pytest 문법이 0줄인 8시간 pytest 강의입니다.

#### 3-10-3. 절벽 해부 (원문 보존 · 출처: 샤드 4 §3 (3.1~3.18))

> 아래 블록은 샤드 원문입니다. 블록 안의 `§`·`C`·`처방 N` 번호는 해당 샤드의 내부 번호이고, 나머지 절은 부록 D에 있습니다.

##### 3.5 [10-02 · 10-03 · 10-08] 시뮬레이션 세금 — 설정 파일 원문을 보여 주지 않는 문제

- **위치**
  - `web/post-mid/unit-10/02-dockerfile-layer-caching-and-api-image.html:46`(29줄 파서), `:136`(57줄 캐시 시뮬레이터, nb[5]), `:321`(76줄 `.dockerignore` 엔진, nb[9]) — `FROM python` 0회
  - `web/post-mid/unit-10/03-docker-compose-api-postgres-and-volumes.html` — compose YAML은 `yaml.safe_load` 결과로만
  - `web/post-mid/unit-10/08-github-actions-cicd-and-deploy-gate.html:54`(31줄 감사기) — `runs-on`·`steps:` 0회
  - 원본 크기: `deploy/unit-10/Dockerfile` 26줄, `docker-compose.yml` 41줄, `ci-cd-workflow.yml` 59줄
- **왜 막히는가**: 학생은 Docker를 배우러 와서 `fnmatch`·`hashlib` 연쇄 해시·`urlparse`·`json.loads(cmd_args[-1])` 같은 **Docker보다 어려운 Python 메타 코드**를 읽어야 합니다. 그리고 정작 팀 프로젝트에서 직접 써야 할 26줄짜리 Dockerfile은 위에서 아래로 한 번도 읽지 않습니다.
- **완화 처방**
  - 각 강의 1절을 **"원문 정독 + 줄별 주석 표"** 로 시작: Dockerfile 26줄, compose 41줄, workflow 59줄 전문을 `code-hl` 팝오버로 줄마다 해설.
  - **실제 실행 셀**(Docker 설치 환경 전제, 미설치 시 스킵 가드): `docker build -t care-agent-api:dev -f deploy/unit-10/Dockerfile .` → 두 번째 빌드에서 `CACHED` 로그를 **눈으로** 확인. 그 후 SHA-256 시뮬레이터는 "원리 심화(선택)"로 강등.
  - `.dockerignore` 엔진(76줄)은 삭제하고 `docker build` 컨텍스트 크기 출력(`=> transferring context: 19kB`) 비교로 대체.
  - 10-08: 워크플로 YAML을 GitHub의 실제 Actions 탭 스크린샷(성공/차단 2장)과 함께 제시.

##### 3.6 [10-04] 백업 강의 안의 "에이전트 공학 수업" — 159줄 단일 셀

- **위치**: `web/post-mid/unit-10/04-db-backup-restore-and-restart-drill.html:47` (CODE#1, **159줄**, nb[1]), `:222`(82줄, nb[3]), `:318`(42줄), `:460`(45줄)
- **왜 막히는가**
  1. 학습 목표는 "백업·복원 드릴"인데, 첫 셀에서 `class DeterministicBackupDrillModel(BaseChatModel)`(`_llm_type` 프로퍼티, `bind_tools`→`model_copy(update=...)`, `_generate`→`ChatResult(generations=[ChatGeneration(...)])`)을 만나게 됩니다. **`BaseChatModel` 서브클래싱은 과정 어디에서도 정식으로 가르친 적이 없습니다**(웹 페이지 0회).
  2. 같은 셀에 중첩 `@tool` 클로저, `FOR UPDATE`, `INSERT ... RETURNING`, `conn.transaction()`이 함께 들어 있어, 학생은 백업이 아니라 "에이전트 내부 구조"에서 이탈합니다.
  3. `pg_dump`/`pg_restore`는 **실행되지 않고 문자열로 출력만**(L318 셀 `PG_DUMP_CMD`) 되며, 대신 비표준적인 psycopg 바이너리 `COPY`로 백업합니다 → 실무에서 쓰는 도구와 교재의 도구가 다릅니다. (과제 지시문에 "subprocess pg_dump"로 기술되어 있으나 실제 구현은 `cursor.copy("COPY ... TO STDOUT (FORMAT BINARY)")`입니다.)
  4. 신규 개념 15개: `REPEATABLE READ READ ONLY`, 바이너리 COPY, FK 역순 `TRUNCATE ... RESTART IDENTITY`, `setval(pg_get_serial_sequence(...))`, 정규화 JSON SHA-256 지문, 재귀 자기호출 지문 함수 등.
- **완화 처방**
  - **결정론 모델과 에이전트 팩토리를 `langchain_lecture.fakes` / 공용 헬퍼로 이동**하고 셀에는 `drill_agent = build_drill_agent(SCHEMA, saver)` 1줄만 남김. (가짜 모델 통합안은 §6.4 참조.)
  - **CODE#1을 5셀로 분할**: ① 경로·스키마 준비, ② 시드 + 기처리 환불 1건, ③ (헬퍼 호출) HITL 대기 체크포인트 생성, ④ "체크포인트 테이블에 무엇이 들어 있나" `SELECT thread_id, checkpoint_id FROM checkpoints` 관찰, ⑤ 기준선 출력.
  - **`pg_dump` 실물 실행을 주 경로로**: `subprocess.run(["docker","exec","care-pgvector-db","pg_dump","-U",...,"-Fc","-n",SOURCE_SCHEMA,"tossbank_llm"], stdout=f)` → `pg_restore --schema=...`로 복구. 바이너리 COPY 방식은 "단일 트랜잭션 스냅샷 원리 심화(선택)"로 강등.
  - `setval` 함정은 "복원 직후 INSERT → `UniqueViolation`"을 **일부러 터뜨려 본 뒤** 고치는 2셀 구성으로(실패 우선 학습).

##### 3.7 [10-06] EC2 배포 강의에 EC2 절차가 없다

- **위치**: `web/post-mid/unit-10/06-aws-ec2-deploy-reverse-proxy-and-runbook.html` 1절 Bash 5줄(git clone → cp → chmod → compose up → curl), `:290`(60줄, nb[9]), **`:293` 저자 로컬 경로 하드코딩 `"/Users/mhso/.docker/bin/docker"`**
- **왜 막히는가**: 인스턴스 생성(AMI·타입·키페어·보안 그룹 연결), `ssh -i key.pem ubuntu@IP`, Docker/Nginx 설치(`apt`), `/etc/nginx/sites-available` → `sites-enabled` 심볼릭 링크, `systemctl` 개념이 모두 빠져 "Bash 5줄"을 어디서 실행해야 하는지 모릅니다. 또한 하드코딩된 개인 경로는 학생 환경에서 의미가 없고, 교재 신뢰도를 떨어뜨립니다.
- **완화 처방**: "EC2 0→배포 12단계 체크리스트"(콘솔 스크린샷 6장 + 명령어) 섹션을 1절 앞에 신설, Nginx 설정 파일 배치 3명령(`sudo tee /etc/nginx/sites-available/care`, `ln -s`, `nginx -t && systemctl reload nginx`) 명시. L293의 개인 경로는 `os.environ.get("DOCKER_BIN")` 폴백으로 교체(교재 수정 권고).

##### 3.8 [10-07] pytest 문법 0줄의 8시간 pytest 강의

- **위치**: `web/post-mid/unit-10/07-pytest-api-and-agent-smoke-suite.html:89`(AST 함수명 추출), `:213`(90줄, nb[5] 시나리오 재연), `:359`(`subprocess` pytest 실행). 실제 테스트: `tests/test_care_service_smoke.py` 557줄, `test_hitl_pause_restart_persistence_and_concurrent_approve` L155–299(145줄), `@pytest.mark.asyncio` L64/154/300/389.
- **왜 막히는가**: 학생은 이 강의 후에도 *자기 기능에 대한 테스트 1개*를 쓸 수 없습니다. 12-05/06에서 fixture·`parametrize`·`@pytest.mark.asyncio`가 무해설로 쏟아질 때 기반이 없습니다. 또한 10-07이 보여 주는 시나리오는 09-04/05의 노트북 셀과 사실상 동일 → 8시간 중 상당 부분이 반복.
- **완화 처방**
  - **"pytest 3단계 다리" 1시간 블록 신설**(10-07 1절 앞):
    ```python
    # tests/test_step1.py — 순수 함수
    def test_mask_phone():
        assert mask_korean_pii("010-1234-5678") == "010-****-5678"
    # tests/test_step2.py — fixture
    import pytest
    @pytest.fixture
    def schema():
        init_care_desk_schema("care_t2", reset=True); yield "care_t2"
    def test_seed_rows(schema):
        assert count_rows(schema, "orders") == 5
    # tests/test_step3.py — async + ASGITransport
    @pytest.mark.asyncio
    async def test_health(api_client): assert (await api_client.get("/health")).status_code == 200
    ```
    → `conftest.py`의 `api_client` fixture를 **화면에 전문 게재**(12-06이 재사용하는 바로 그 패턴).
  - 557줄 테스트 파일에서 `test_auth_readonly_streaming_and_prompt_injection_defense`(L65–153) 하나를 **줄별 해설**로 정독.
  - 학생 미션을 "AST로 함수 목록 보기"에서 **"`test_reject_keeps_delivered`를 직접 작성해 통과시키기"** 로 교체.


### 3-11. Unit 10B · Deep Agents·하네스 엔지니어링 (80일차 · 8h)

**요약**: 강의 3편 · 평균 **8.00** · 최고 8.5 (10B-02) · S 0건  · M 1건 (10B-02(+1.5))

#### 3-11-1. 강의별 전수 표

| 강의 ID | 제목 | 체감 난이도 | 샤드 Δ | 정규화 Δ | 판정 | 최대 셀 / 총 코드 | 신규 개념 | 핵심 병목 요약 |
|---|---|---|---|---|---|---|---|---|
| **10B-00** | 바이브 코딩을 넘어 하네스 엔지니어링으로 (index) | 5.5 | −0.5 | (인덱스) |  | 34 / 34 | 10 | U08 수동 구현 ↔ `deepagents` ↔ 코딩 하네스 대응표는 탁월한 다리. 미리보기 코드가 이미 34줄 |
| **10B-01** | Deep Agents 아키텍처와 가상 FS 무손실 오프로딩 | 7.0 ★ | +1.5 | +1.0 (vs 10-08) |  | 60 / 244 | 10 | `CompositeBackend` 최장 접두사, `StoreBackend` 키 접두사 제거 규칙(`/memories` 벗김), `FilesystemPermission` first-match. 실제 LLM 호출에 엄격한 `assert`(도구 궤적 `['grep','task']`처럼 예상 외 호출 발생 가능) → 학생 환경 플래키 위험 |
| **10B-02** | 코딩·분석 하네스: AGENTS.md · SKILL.md · 서브에이전트 · 비전 | **8.5** ★ | **+1.5** | +1.5 | **M** | **112** / 331 | 12 | L48 112줄: **코드 속 문자열 속 코드**(테스트·소스를 삼중 따옴표 문자열로 작성 → `write_text`) 3중 층위 + matplotlib Agg + `subprocess` pytest. L173 83줄: SHA-256 변조 탐지 + 클린룸 `uv run --active` + `VIRTUAL_ENV=sys.prefix` 트릭 + `SubAgent` TypedDict + `StateGraph`→`CompiledSubAgent`. `use_responses_api=True` 함정 |
| **10B-03** | 하네스 보안 경계와 API 비용 $0 결정론 테스트 (2h) | **8.5** ★ | 0 (밀도 최대) | 0 | Q 시간 대비 밀도 최대 | **129** / 377 | 15 | **2시간에 129줄(L44)·102줄(L393) 셀**. L393 셀은 `InterruptOnConfig(when=lambda req: req.tool_call["args"]...)`, 저/고위험 하네스, `interrupt_after`+`update_state(as_node=)`, 아키텍처 결정 함수 — 서로 무관한 4주제 묶음. `Overwrite`, `DockerExecutionPolicy`, `RedactionRule.resolve().apply()`(설정만 하고 실행은 안 함) |

#### 3-11-2. 곡선 형태

평균 **8.0으로 과정 최고**인데 8h뿐입니다. 10B-00의 "Unit 08 수동 구현 ↔ deepagents ↔ 코딩 하네스" 대응표는 **탁월한 다리**입니다. 10B-03은 2h에 129·102줄 셀이 있습니다.

#### 3-11-3. 절벽 해부 (원문 보존 · 출처: 샤드 4 §3 (3.1~3.18))

> 아래 블록은 샤드 원문입니다. 블록 안의 `§`·`C`·`처방 N` 번호는 해당 샤드의 내부 번호이고, 나머지 절은 부록 D에 있습니다.

##### 3.9 [10B-02 · 10B-03] Deep Agents — 시간 대비 최고 밀도

- **위치**
  - `web/post-mid/unit-10b/02-coding-and-analysis-harness-skills-subagents.html:48`(**112줄**, nb[1]), `:173`(83줄, nb[3]), `:269`(60줄, nb[5])
  - `web/post-mid/unit-10b/03-harness-guardrails-hitl-and-deterministic-testing.html:44`(**129줄**, nb[1]), `:393`(**102줄**, nb[9]), `:190`(47줄), `:267`(46줄), `:327`(53줄)
- **왜 막히는가**
  1. **10B-02 L48**: Python 코드 안에 *Python 소스를 문자열로* 작성하고(`BUGGY_DISCOUNT_CODE = '''def calc_...'''`), 그 안에 다시 *테스트 코드를 문자열로*(`TEST_DISCOUNT_CODE`) 넣습니다. 학생은 "어느 들여쓰기가 어느 파일의 것인가"를 추적해야 하는 3중 층위 부하를 받습니다.
  2. **10B-02 L173**: `uv run --active pytest` + `env={**os.environ, "VIRTUAL_ENV": sys.prefix, "PYTHONPATH": ...}` — 가상환경 내부 동작을 모르면 이해 불가한 환경변수 트릭.
  3. **10B-03(2시간)**: 129줄 + 102줄 셀, 신규 API 약 15종. L393 셀은 `InterruptOnConfig(when=lambda req: req.tool_call["args"]["touches_transfer_limit"] or ...)`, 저/고위험 하네스 팩토리, `StateGraph` + `interrupt_after` + `update_state(as_node=...)`, 아키텍처 결정 함수 — **서로 무관한 4주제**를 한 셀에 담았습니다.
  4. 10B-01/02/03 모두 실제 `gpt-4o-mini` 호출 결과에 엄격한 `assert`(예: `"task" in repair_tools`, 서브에이전트 2종 위임)를 겁니다 → 모델 버전·날짜에 따라 학생 환경에서 **비결정적 실패** 가능.
- **완화 처방**
  - **소스·테스트 문자열을 실제 파일로 분리**: `data/unit-10b/group_discount_buggy.py`, `data/unit-10b/test_group_discount.py`를 저장소에 두고 노트북은 `shutil.copytree`만. HTML에는 두 파일을 일반 코드 블록으로 게재.
  - **10B-03을 3시간으로 확대하거나 Part 분리**: ① HITL 3결정(현 L44를 reject/edit/approve 3셀로), ② `Overwrite` + 샌드박스 정책(개념 위주), ③ $0 결정론 테스트(현 L327 + L393의 A/B), ④ 화이트박스 상태 주입(현 L393 하단) — L393은 최소 3셀로 분할.
  - **LLM 단언 완화**: 실제 LLM 셀은 `assert` 대신 `check(...)` 소프트 검증(경고 출력) + "결정론 대역판"을 쌍으로 제공해 수업 중 재현성 확보.
  - 10B-03 L327의 `FakeChatModelWithTools`(5줄)를 **10-04·11-04보다 먼저** 소개하도록 순서를 재배치하거나, 공용 `fakes` 모듈로 승격(§6.4).


### 3-12. Unit 11 · 실서비스 검증·운영 (81~85일차 · 40h)

**요약**: 강의 8편 · 평균 **7.12** · 최고 9.0 (11-04) · S 2건 (11-04(+3.0), 11-08(+2.5)) · M 0건 

#### 3-12-1. 강의별 전수 표

| 강의 ID | 제목 | 체감 난이도 | 샤드 Δ | 정규화 Δ | 판정 | 최대 셀 / 총 코드 | 신규 개념 | 핵심 병목 요약 |
|---|---|---|---|---|---|---|---|---|
| **11-00** | 4대 검증 기둥 · 8강 로드맵 (index) | 4.5 | −4.0 | (인덱스) |  | 14 / 14 | 8 | 정돈된 개관 |
| **11-01** | 실서비스 E2E 단일 Trace와 5대 버전 매니페스트 | **8.5** ★★ | **+4.0** | 0 (vs 10B-03) | Q 개념 전환 고원(인덱스 대비 +4.0) | **114** / 447 (nb 숨김 93) | 13 | L92 100줄 `InMemoryTraceCollector`를 `client=`에 **덕타이핑**으로 주입(프로토콜 미설명). L305 114줄. **숨김 `nb[6]` 93줄**: `fetch_order_from_db`·`retrieve_policy_chunks`·`generate_care_answer` — HTML CODE#3이 호출하지만 정의는 HTML 0회. L558 63줄 OTel: `TracerProvider`/`SimpleSpanProcessor`/`InMemorySpanExporter`/`Client(tracing_mode="otel")`/`LangChainTracer` 콜백/`configure_trace_policy` |
| **11-02** | 운영 RAG 심화: 기준일·개정판 3분리 채점 | 7.5 | −1.0 | −1.0 |  | **132** / 285 (nb 숨김 83) | 9 | L226 132줄 `run_rag_variant`(3모드 + 구조화 출력 + 날짜 라우팅 + `used_chunk_ids`→쪽 역매핑 + 3쪽→2쪽 병합 + 단언). **6문항 골든셋 `TEMPORAL_EVAL_CASES`가 숨김 `nb[4]`** — 모든 셀이 `TEMPORAL_EVAL_CASES[1]`을 참조하나 정의는 화면에 없음. `eval_utils` 블랙박스 |
| **11-03** | `AgentEvals` ① 궤적 매칭 4모드와 인자 정합성 | 6.0 | −1.5 | −1.5 |  | 74 / 354 | 8 | **샤드 내 가장 잘 설계된 강의**: 도메인 전환(맛집 예매)으로 배경지식 부담 제거, `make_traj` 헬퍼, 5×4 판정 행렬. 실제 LLM 단언(`score_booking_strict is True`)은 플래키 소지 |
| **11-04** | `AgentEvals` ② HITL 승인 선행과 PostgreSQL 부작용 교차 감사 | **9.0** ★★ | **+3.0** | +3.0 | **S** | **199** / 455 | 12 | **L146 199줄 — 샤드 최대 단일 블록**: 기준 궤적 + `DeterministicAuditChatModel(BaseChatModel)` + 3변형 에이전트 팩토리 + 실행 러너. 강의의 핵심 방어선인 **부분 고유 인덱스 `uq_active_refund_per_order`의 `CREATE UNIQUE INDEX ... WHERE` DDL은 `src/langchain_lecture/post_mid_db.py:99`에만 있고 HTML 0회** |
| **11-05** | 단일 변인 통제 파레토 비교 · 음성 대조군 | 7.0 | −2.0 | −2.0 |  | 110 / 339 (nb 숨김 **121**) | 10 | L53 110줄 중 약 75%가 SOP 데이터 딕셔너리("데이터 벽"). **숨김 `nb[6]` 121줄**: `ALL_15_TOOLS`·`load_skill`·`WORKLOAD_CASES`. "파레토 게이트"는 실제로는 제약 하 최소비용 선택(프런티어 계산 아님), n=6 지연 표본의 P95는 통계적으로 무의미(비용에만 단서 부기) |
| **11-06** | 실물 CI 배포 차단 게이트와 종료 코드 | 6.5 | −0.5 | −0.5 |  | 69 / 213 | 8 | 10-08 반복(547줄 게이트 블랙박스를 `importlib`로 로드 + 최상위 `await`). L268 `src.replace("mask_korean_pii(", "str(")` 변이 테스트는 탁월하나 "뮤테이션 테스트"라는 이름이 이 강의엔 없음(12-10에서야 등장) |
| **11-07** | 카나리 모니터링 · 피드백 집계 | 5.0 | −1.5 | −1.5 |  | 61 / 159 (nb 숨김 61) | 7 | 순수 Python 규칙 엔진. **숨김 `nb[4]` 61줄**(로그 생성기·백분위 함수) → HTML의 `logs_by_window`·`ALL_WINDOW_NAMES`가 출처 없이 등장 |
| **11-08** | 운영 실패 Trace → 회귀 편입 → Holdout 승인 | 7.5 ★ | **+2.5** | +2.5 | **S** | 103 / 404 | 9 | L279 103줄 `run_v2_repaired_service`가 11-02 `run_rag_variant` 로직과 거의 중복. L185 83줄은 대부분 문항 데이터. 출력에서 `"1,2,3쪽"` 인용이 `expected_pages=[1]`인데 `cite=1.0` — 채점 규칙 불투명. **L581 "멀티스테이지 Dockerfile"** 역참조 오류 |

#### 3-12-2. 곡선 형태

11-01은 8.5로 시작합니다(10B-03 고원 유지, 인덱스 대비 +4.0). 11-03은 휴지(**샤드 4 범위에서 가장 잘 설계된 강의**), 11-04 **S**(+3.0), 11-07 휴지 → 11-08 **S**(+2.5)로 톱니가 이어집니다. 숨김 셀 4개(337줄)가 있습니다.

#### 3-12-3. 절벽 해부 (원문 보존 · 출처: 샤드 4 §3 (3.1~3.18))

> 아래 블록은 샤드 원문입니다. 블록 안의 `§`·`C`·`처방 N` 번호는 해당 샤드의 내부 번호이고, 나머지 절은 부록 D에 있습니다.

##### 3.10 [11-01] 단원 경계 급등 — 덕타이핑 클라이언트 + 숨김 헬퍼 + OTel SDK

- **위치**: `web/post-mid/unit-11/01-service-end-to-end-trace-and-version-manifest.html:92`(100줄, nb[2]), `:203`(63줄, nb[4]), `:305`(**114줄**, nb[8]), `:558`(63줄, nb[14]), **숨김 nb[6] 93줄**(`fetch_order_from_db`/`retrieve_policy_chunks`/`generate_care_answer`, HTML 정의 0회)
- **왜 막히는가**
  1. `with tracing_context(enabled=True, client=trace_collector)`에서 **우리가 만든 클래스를 LangSmith 클라이언트 자리에 끼워 넣는** 덕타이핑(=`create_run`/`update_run` 메서드만 있으면 됨)을 설명하지 않아, 학생은 "이게 왜 동작하지?"에서 멈춥니다.
  2. CODE#3(L305)이 호출하는 3개 함수의 정의가 웹에 없어, 단일 Trace 아래 `['llm','retriever','tool']` 자식이 **왜** 생기는지(각 함수에 `@traceable(run_type=...)`이 붙어 있기 때문) 추론할 수 없습니다.
  3. OTel의 Provider → Processor → Exporter 3단 파이프라인을 개념 그림 없이 6줄 boilerplate로 조립합니다. `configure_trace_policy`는 **전역 상태**를 바꾸므로 `finally`에서 원복하는 이유도 핵심인데 주석 한 줄뿐.
- **완화 처방**
  - **숨김 nb[6]을 HTML로 승격**(93줄 → 3개 함수 각 25~30줄, `@traceable(run_type="tool"|"retriever"|"llm")` 부분 하이라이트).
  - **"클라이언트 덕타이핑" 박스**: "LangSmith `Client`가 하는 일은 `create_run(**kw)`·`update_run(id, **kw)` 두 메서드 호출뿐 → 같은 이름의 메서드를 가진 객체면 무엇이든 대신할 수 있다(Python의 덕 타이핑)". 10줄짜리 `PrintingClient` 예시로 먼저 체험.
  - **OTel 3단 그림**(Span 생성 → Processor(즉시/배치) → Exporter(메모리/OTLP)) + "망분리 금융사에선 Exporter만 사내 Collector로 바꾼다"는 1문장.
  - CODE#1(100줄)을 ① 재귀 마스킹 함수, ② `InMemoryTraceCollector`, ③ 스키마·색인 준비 3셀로 분할.

##### 3.11 [11-02 · 11-05 · 11-07] 숨김 골든셋·도구·로그 — "어디서 왔는지 모르는 변수"

- **위치**: 11-02 숨김 nb[4] 83줄(`TEMPORAL_EVAL_CASES`), HTML `:141`에서 `TEMPORAL_EVAL_CASES[1]` 참조 / 11-05 숨김 nb[6] 121줄(`ALL_15_TOOLS`·`load_skill`·`WORKLOAD_CASES`) / 11-07 숨김 nb[4] 61줄(`build_window_logs`·`aggregate_slot_metrics`·`calc_percentile`), HTML `:144`에서 `logs_by_window` 참조
- **왜 막히는가**: 평가 강의의 핵심은 *데이터셋 설계*인데, 그 데이터셋 자체가 웹 교재에 없습니다. 학생은 "T02가 뭐지?", "W2 로그는 어떤 분포로 만들었지?"를 알 수 없어 결과 해석을 그대로 믿게 됩니다(평가 교육의 역설).
- **완화 처방**: 각 숨김 셀을 HTML에 **"데이터 카드"** 형태(문항 ID·질문·기대 판본·must_include 표)로 게재하고 코드 전문은 접기(`<details>`). 11-05의 SOP 9종은 `data/unit-11/extra_sops.json`으로 이동해 110줄 셀을 25줄로.

##### 3.12 [11-04] 199줄 셀 + 화면에 없는 핵심 방어선

- **위치**: `web/post-mid/unit-11/04-approval-order-and-db-side-effect-audit.html:146`(**199줄**, nb[4]), `:46`(86줄, nb[2]), `:443`(75줄, nb[10]). 부분 고유 인덱스 DDL: `src/langchain_lecture/post_mid_db.py:99`(`CREATE UNIQUE INDEX IF NOT EXISTS uq_active_refund_per_order ...`), 11-04 HTML `CREATE UNIQUE INDEX` 0회.
- **왜 막히는가**
  1. 199줄은 학생이 한 화면에서 구조를 파악할 수 있는 한계를 4배 이상 초과합니다. 기준 궤적 데이터, 가짜 모델 클래스, 에이전트 팩토리(3변형), 실행 러너가 한 덩어리입니다.
  2. 강의 결론 "운영 DB는 부분 고유 인덱스가 중복 쓰기를 `ROLLBACK`한다"의 근거가 되는 SQL을 볼 수 없어, `UniqueViolation`이 마법처럼 발생합니다. "부분(partial) 인덱스"의 `WHERE` 조건(활성 환불만 유일)이 핵심인데 개념이 전달되지 않습니다.
- **완화 처방**
  - **199줄을 4셀로**: ① `REFERENCE_REFUND_TRAJ`(28줄), ② `DeterministicAuditChatModel`(→ 공용 `fakes`로 이동 시 3줄), ③ `build_refund_audit_agent`(52줄, 변형 3종 표로 먼저 요약), ④ `execute_hitl_audit_run`(50줄).
  - **부분 고유 인덱스 DDL을 1절에 게재** + 미니 실험: 같은 주문에 `ticket_status='REJECTED'` 티켓은 여러 건 허용되지만 `'APPROVED'` 활성 환불은 2건째에서 막히는 3줄 SQL 실습.
  - 11-04 도입부에 "이 강의의 가짜 모델은 10-04·10B-03과 같은 원리" 연결 박스.

##### 3.13 [11-08] 쉬운 11-07 직후의 +2.5 급등과 11-02 로직 중복

- **위치**: `web/post-mid/unit-11/08-production-incident-to-regression-loop.html:279`(103줄, nb[8]), `:185`(83줄, nb[6]), `:90`(70줄, nb[4]), `:581`("멀티스테이지 Dockerfile")
- **왜 막히는가**: `run_v2_repaired_service`가 11-02 `run_rag_variant`의 판본 필터·`used_chunk_ids` 역매핑·2/3쪽 병합을 다시 103줄로 풀어 써서, 학생은 "새 개념인지 반복인지" 구분하지 못한 채 전부 다시 읽습니다. 또한 출력(`1,2,3쪽` vs `expected_pages=[1]`인데 `cite=1.0`)이 채점 규칙에 대한 의문을 남깁니다.
- **완화 처방**: 11-02의 함수를 `langchain_lecture.rag_service.answer_with_citations()`로 공용화하고 11-08에서는 **추가된 4중 방어선 차이(diff)만** 보여 주기(`- 기존 / + 수리`의 diff 블록 형식). `validate_citations` 채점 규칙(초과 쪽 허용 여부)을 1문단 명시. L581 "멀티스테이지" 표현 정정 권고.


### 3-13. Unit 12 (Special) · 바이브코딩·에이전틱 SW 공학 (Part 1 = 43일차 · Part 2 = 86~87일차)

**요약**: 강의 12편 · 평균 **5.96** · Part 1 평균 **4.50** · Part 2 평균 **6.69** · 최고 8.5 (12-12) · S 1건 (12-11(+2.0)) · M 1건 (12-09(+1.5))

#### 3-13-1. 강의별 전수 표

| 강의 ID | 제목 | 체감 난이도 | 샤드 Δ | 정규화 Δ | 판정 | 최대 셀 / 총 코드 | 신규 개념 | 핵심 병목 요약 |
|---|---|---|---|---|---|---|---|---|
| **12-00** | 에이전틱 소프트웨어 공학으로 (index · **43일차**) | 5.0 ★(시점) | ≈0 (U06-10 추정 대비) | (인덱스) | Q 43일차 선수 역전 | 19 / 48 | 14 | 🌱 43일차 가드 + 1줄 용어집은 **좋은 장치**. 그러나 같은 페이지가 Docker PG16 + FastAPI 5계층 + React/Vite/TS/Tailwind 트리, 3종 CLI 설치(`claude`/`codex`/`agy`)를 첫 화면에 노출(FastAPI 5회·PostgreSQL 6회·409 6회·MCP 8회) |
| **12-01** | 바이브코딩 개요와 유료 플랜 모델·Effort 전략 | 4.5 | −0.5 | −3.0 (vs 06-10) | Q 43일차 선수 역전 | 17 / 46 | 10 | **🌱 박스 없음**(02·03·04에는 있음). 안티패턴 코드가 `@app.post` FastAPI + sqlite + `eval` + f-string SQL — 43일차엔 FastAPI·SQL 모두 미학습. 3개 에이전트×모델×Effort 표와 설정 파일 3종이 첫날부터 |
| **12-02** | 실패하는 바이브코딩 10대 케이스북 | 4.0 | −0.5 | −0.5 | Q 43일차 선수 역전 | 15 / 15 | 12 | 🌱 있음. Case 09 비동기 psycopg3 `UPDATE ... RETURNING`(명시적으로 "건너뛰세요"). **L253 자가진단 5문항 중 3문항이 43일차 Streamlit 팀에 적용 불가**(npm 허용목록, `goal_id` 403 테스트, Pydantic↔TypeScript Enum) |
| **12-03** | `AGENTS.md`·`CLAUDE.md`와 컨텍스트 위생 | 4.5 | +0.5 | +0.5 | Q 43일차 선수 역전(pytest) | 28 / 99 | 9 | 🌱 + **"43일차 즉시 치환 템플릿"** — Part 1 최고의 비계. 단 템플릿(L138)이 `uv run pytest -q`를 필수 검증 명령으로 요구 — pytest는 전반부 0회, 정식 문법은 86일차에야 등장 |
| **12-04** | SDD 명세 주도 개발 (`EARS`·`specs/`·`/plan`) | 5.0 ★(시점) | +0.5 | +0.5 | Q 43일차 선수 역전(EARS 예시) | 18 / 58 | 8 | 🌱 + RAG 템플릿 있음. 그러나 EARS 5유형 **예시 5행 전부** REST/HTTP/SSE(`POST /api/goals/decompose`, `201`, `401/403/409`, `DAYPILOT_AGENT_MODE`) — EARS 문법 자체를 이해하려면 미학습 API 어휘부터 해독해야 함(409×7, SSE×6, pytest×9). 템플릿(L177)이 `tests/test_rag_abstain.py` 작성 요구 |
| **12-05** | 실용 DDD와 브라운필드 레거시 리팩터링 (**86일차**) | 6.5 | −1.0 (11-08 대비) | −1.0 (vs 11-08) | Q 43일 공백 재진입 | 67 / 211 | 11 | **웹 교재 전체에서 `@pytest.fixture(autouse=True)` + `yield` 첫 등장**(L206). L277 67줄: `StrEnum`·`ZoneInfo`(둘 다 첫 등장)·`field_validator`·`model_validator(mode="after")`. 43일 공백 후 Part 1 용어 재활성화 장치 없음 |
| **12-06** | 에이전틱 TDD와 테스트 변조 차단 | 6.5 | 0 | 0 |  | 61 / 184 | 9 | `api_client` fixture가 이름으로 주입되나 `conftest.py` 미노출(DI 마법), `@pytest.mark.asyncio` 무해설, `parametrize`는 언급만. 반열린 구간·올림 분 계산 |
| **12-07** | 하네스 ① Skills 생태계와 커스텀 SKILL.md | 5.5 | −1.0 | −1.0 |  | 27 / 91 | 8 | Node 툴체인(`npx skills find`)이 괄호 주석 하나로 처음 등장 — 과정 전체에 Node 설치 단계 없음. U08-04 연결은 우수 |
| **12-08** | 하네스 ② MCP와 `FastMCP` 도메인 서버 | 6.0 | +0.5 | +0.5 |  | 59 / 116 | 9 | U08-09 브리지 양호. 설정 포맷 3종(`.mcp.json`/`config.toml`/`mcp_config.json`) 병렬 |
| **12-09** | 하네스 ③ Hooks 보안 차단과 품질 게이트 | 7.5 ★ | **+1.5** | +1.5 | **M** | 44 / 183 | 11 | 정규식 중심 `pre_tool_guard`(복합 교대 그룹), **서로 호환되지 않는 훅 JSON 스키마 3종**(snake/camel, `deny`/`block`/`continue`) + Starlark `prefix_rule` + `node_modules/.bin/tsc` |
| **12-10** | 하네스 ④ Subagents & `git worktree` | 5.5 | −2.0 | −2.0 |  | 17 / 72 | 8 | U01-14 worktree·U08-15 GEV와의 연결 명시 — 좋은 다리. 대부분 설정 |
| **12-11** | DayPilot ① PostgreSQL · FastAPI · 에이전트 | 7.5 ★ | **+2.0** | +2.0 | **S** | 55 / 187 | 12 | L100 `psycopg.sql.SQL(f"...{{}}...").format(sql.Identifier)` 이중 중괄호, `UUID`·`ANY(%s)`·JSONB. L227 `@app.exception_handler`×3·`CORSMiddleware`·`Annotated[..., Depends()]` 별칭 — **U09에선 쓰지 않은 관용구**. SSE 형식이 U09의 `data: {"type":...}`에서 `event: token` 명명 이벤트로 바뀜 |
| **12-12** | DayPilot ② React(TS+Tailwind) 프론트 & 브라우저 E2E | **8.5** ★★ | +1.0 (실질 +4.0) | +1.0 | Q 실질 +4.0(JS 공백) | 56 / 117 | **16** | 5행 입문 표가 전부. **L44 전제("Unit 09에서 `getElementById`까지 배웠더라도")가 사실과 다름**. L123 56줄 TS(제네릭 `<T>`, `Promise<T>`, `as`, `??`, `public readonly` 생성자 매개변수 속성, 스프레드, `import.meta.env`), L187 45줄 TSX(훅·`Promise.all`·JSX 주석·props). `props` 개념명 0회, `npm install`/`npm run dev`/Node 버전 안내 0회(README에만). 실제 프론트 약 1,295줄 |

#### 3-13-2. 곡선 형태

**Part 1(43일차)** 평균 4.5로 수치상 휴지기지만, 실제로는 **선수지식 역전**입니다(§4-C-2). **Part 2(86~87일차)** 평균 6.69이고, 12-09 **M**, 12-11 **S**, 12-12는 실질 +4.0입니다. 노트북은 없고 HTML만 있습니다.

#### 3-13-3. 절벽 해부 (원문 보존 · 출처: 샤드 4 §3 (3.1~3.18))

> 아래 블록은 샤드 원문입니다. 블록 안의 `§`·`C`·`처방 N` 번호는 해당 샤드의 내부 번호이고, 나머지 절은 부록 D에 있습니다.

##### 3.14 [Unit 12 `00~04` @ 43일차] 선수지식 역전 — 가드는 있으나 새는 곳

- **위치 & 증거**
  - 43일차 시점 학생 이수 범위: U01(Python)~U06(LangSmith 평가). **미이수**: SQL(U07), `create_agent`/MCP/HITL(U08), FastAPI/SSE/JS(U09), Docker/pytest/CI(U10).
  - `web/post-mid/unit-12/index.html:47` 🌱 가드 + 1줄 용어집(우수) — 그러나 같은 페이지에 DayPilot 트리(Docker PG16 + FastAPI 5계층 + React/Vite/TS/Tailwind), 용어 빈도: FastAPI 5·PostgreSQL 6·Docker 5·409 6·MCP 8.
  - `12-01`: 🌱 박스 **없음**. 안티패턴 코드 `@app.post("/replan")` + sqlite + `eval` + f-string SQL(HTML L132 부근, 17줄). 용어 풀이는 L158 "출력 결과 읽기" 안에만.
  - `12-02:253` 자가진단 5문항 중 #1(npm/PyPI 허용목록), #2(`goal_id`/`confirmation_id` 403 테스트), #3(Pydantic↔TypeScript Enum)이 Streamlit+Chroma 팀에 **적용 불가**.
  - `12-03:138` 43일차 템플릿의 필수 검증 명령 `uv run pytest -q` — 전반부 pytest 0회.
  - `12-04`: EARS 5유형 예시 표 5행 전부 REST/SSE/`create_agent` 모드 예시(409×7, SSE×6, pytest×9). `:177` 템플릿이 `tests/test_rag_abstain.py` 요구.
- **왜 막히는가**: 43일차 학생은 "EARS 문법"을 배우러 왔는데, 예시를 이해하려면 `POST /api/goals/decompose`, `201 Created`, `include_unfinished=true`, `409 Conflict`부터 해독해야 합니다. 🌱 안내는 "외우지 말라"고 하지만, **예시 자체를 이해하지 못하면 EARS 변환 연습이 불가능**합니다. 또 템플릿이 요구하는 pytest를 실제로 돌리려 할 때 첫 테스트 파일을 쓸 방법이 없습니다.
- **완화 처방**
  - **12-01 상단에 🌱 가드 추가**(다른 페이지와 동일 문구 + 12-01 전용 3줄: "아래 코드의 `@app.post`는 Unit 09에서 배울 웹 서버 문법입니다. 오늘은 `eval`·전역 DELETE·f-string SQL 세 가지 위험만 찾으세요").
  - **43일차용 예시 이중화(탭)**: EARS 표·10대 실패 사례·AGENTS.md 정본 각각에 `[43일차 RAG 예시] / [86일차 DayPilot 예시]` 탭. 기존 3탭(에이전트별) UI 인프라를 재사용 가능.
    - 예: Event-driven — *WHEN 사용자가 2025년 구매 주문번호로 반품 기한을 물으면, THE SYSTEM SHALL v1.0 청크만 검색해 "7일"과 `[출처: 문서명, v1.0, 1쪽]`을 반환한다.*
    - 예: Unwanted — *IF 상위 3개 청크 중 질문 판본과 일치하는 청크가 0개이면, THEN THE SYSTEM SHALL 표준 보류 문장을 반환한다.*
  - **12-02 자가진단을 "43일차판 5문항"으로 분기**: ① `.env`가 `.gitignore`에 있는가, ② 허용 패키지 목록이 `AGENTS.md`에 있는가, ③ 판본·쪽수 메타데이터가 모든 청크에 있는가, ④ 보류 문장이 표준화되어 있는가, ⑤ 기능 슬라이스마다 커밋하는가.
  - **pytest 의존 해소**: 43일차 템플릿의 검증 명령을 `uv run python scripts/smoke_rag.py`(`assert` 3줄짜리 스크립트) 또는 U06에서 배운 LangSmith 평가 실행으로 대체하고, "pytest는 Unit 10/12에서 배웁니다" 각주. 혹은 12-03에 **pytest 15분 미니 블록**(`def test_...` + `assert` 2개 + `uv run pytest -q`)을 넣어 선행 학습.
  - **12-00 인덱스의 DayPilot 트리는 접기(`<details>`) 처리**하고 "86일차에 다시 펼치세요" 라벨.

##### 3.15 [12-05] 43일 공백 후 재진입 + fixture 첫 등장

- **위치**: `web/post-mid/unit-12/05-practical-ddd-and-brownfield-refactoring.html:206`(51줄, `@pytest.fixture(autouse=True)` + `yield`), `:277`(67줄, `StrEnum`/`ZoneInfo`/`field_validator`/`model_validator(mode="after")`)
- **왜 막히는가**: Part 1(43일차)에서 배운 Glossary·SSOT·EARS를 43일 만에 다시 쓰는데 **재활성화 장치가 없습니다**. 동시에 웹 교재 최초의 pytest fixture가 설명 없이 등장합니다.
- **완화 처방**: 12-05 서두에 **"Part 1 30초 복습 카드"**(AGENTS.md 4섹션·EARS 5유형·3-Strike Rollback 각 1줄). fixture 박스: "`yield` 앞 = 테스트 전 준비, 뒤 = 테스트 후 정리 — 09-03 `lifespan`과 같은 모양!"이라는 **과거 개념 연결**(학생이 이미 본 패턴 재사용).

##### 3.16 [12-09] 3종 훅 스키마 동시 학습

- **위치**: `web/post-mid/unit-12/09-harness-hooks-security-and-quality-gate.html:88`(44줄 정규식 가드), `:160`(41줄 Stop 게이트), `:240`·`:286`·`:328`(3종 설정 JSON), `:302`(Starlark)
- **왜 막히는가**: 같은 개념(PreToolUse/Stop)을 3개 에이전트의 서로 다른 필드명(`tool_name`/`toolCall`, `permissionDecision`/`decision`, `block`/`continue`)으로 동시에 기억해야 합니다. 정규식(`SECRET_FILE_RE`의 다중 교대 그룹)이 판단 로직의 핵심인데 해설이 없습니다.
- **완화 처방**: 본문은 **학생 본인이 선택한 1개 에이전트 탭 기준으로만** 서술하고(기존 탭 동기화 UI 활용), 어댑터 정규화는 "팀원이 다른 도구를 쓸 때"의 심화 박스로. 정규식은 regex101 링크 + 매칭/비매칭 예시 표 5행.

##### 3.17 [12-11] U09와 다른 FastAPI 관용구

- **위치**: `web/post-mid/unit-12/11-daypilot-fullstack-backend-and-agent.html:100`(55줄, `sql.SQL(f"UPDATE {{}}.pending_confirmations ...").format(self._s)`), `:227`(43줄, `@app.exception_handler`×3, `CORSMiddleware`, `UserIdDep = Annotated[str, Depends(require_user_id)]`)
- **왜 막히는가**: U09에서 `Depends`는 인라인(`user_id: str = Depends(...)`)으로만 썼고, 예외는 `raise HTTPException`으로 직접 던졌으며, CORS는 같은 오리진 정적 서빙이라 등장하지 않았습니다. f-string 안의 `{{}}`(리터럴 중괄호 → `sql.SQL.format` 자리표시자)는 Python 숙련자도 헷갈립니다.
- **완화 처방**: **"U09 ↔ DayPilot 관용구 대응표"** (인라인 `Depends` ↔ `Annotated` 별칭, `raise HTTPException` ↔ 도메인 예외 + `exception_handler`, 정적 서빙 ↔ CORS). `{{}}` 박스: "f-string이 먼저 `{{}}`를 `{}`로 바꾸고, 그 `{}`를 psycopg가 스키마 식별자로 안전하게 채운다"를 2단계 그림으로.

##### 3.18 [12-12] Vanilla JS(사실상 0줄) → React 19 + TypeScript + Tailwind

- **위치**: `web/post-mid/unit-12/12-daypilot-react-frontend-and-browser-e2e.html:42`(5분 입문 사전), **`:44` 전제 문장**, `:123`(56줄 `client.ts`), `:187`(45줄 `App.tsx`). 실제 프론트엔드: `App.tsx` 294줄(`useRef` 세대 카운터 포함), `api/client.ts` 227줄, `types/api.ts` 118줄, 컴포넌트 5종 656줄 — 합계 약 1,295줄. `frontend/package.json`: React ^19, Vite ^6, TS ^5.7, Tailwind ^3.4.
- **왜 막히는가**
  1. **전제 붕괴**: "Unit 09에서 바닐라 JS(`document.getElementById`)까지만 배웠더라도"라고 하지만 U09 HTML에서 `getElementById` 0회, 09-06은 JS 0줄 → 학생의 실제 JS 기준선은 "읽어 본 발췌 2~3조각".
  2. 한 강의(2시간)에 JSX·훅 3종(`useState`/`useEffect`/`useRef`)·`AbortController`·`key` 리마운트·props·TS 인터페이스·제네릭·`Promise.all().then().catch()`·`as`/`??`/`?`·`import.meta.env`·Vite·Tailwind·CORS·Playwright MCP — **신규 개념 16개**.
  3. Node 설치·`npm install`·`npm run dev`·포트 5173 실행 절차가 강의 본문에 없음(README L33–34에만).
  4. `09-09:319`의 "프레임워크 학습을 목표로 삼지 말라 + 353줄 바닐라 재사용"과 상충 → 학생은 최종 프로젝트에서 무엇을 써야 할지 혼란.
- **완화 처방 — "React 읽기 가이드(Reading, not Writing)" 패키지**
  - **L44 전제 문장 정정**(교재 수정 권고): "Unit 09에서는 JS를 발췌로만 읽었으므로, 오늘은 *쓰기*가 아니라 *읽고 지시하기*가 목표입니다."
  - **0단계 환경 박스**: `node --version`(≥20) → `cd apps/daypilot/frontend && npm install && npm run dev` → `http://localhost:5173` 확인 → 백엔드 `:8000` 별도 터미널. 실패 시 3대 증상(CORS 에러, 포트 충돌, `node_modules` 미설치) 표.
  - **"Python 개발자를 위한 TSX 해독 10줄 사전"** 확장(현 5행 → 10행): props(=함수 인자), `export function App()`(=컴포넌트=함수), `{}` 안 JS 표현식, `className`, 이벤트 `onClick={() => ...}`, `useState`(= `st.session_state`), `useEffect(fn, [deps])`(= "deps가 바뀌면 다시 실행"), `?.`/`??`, 제네릭 `<T>`(= `list[T]`), `as`(= `typing.cast`).
  - **"한 컴포넌트 정독" 실습**: 가장 짧은 `BulkConfirmModal.tsx`(83줄)를 줄별 해설 → 학생 미션은 "버튼 문구 하나 바꾸고 `npx tsc --noEmit` 통과시키기"(쓰기 부담 최소).
  - **선택지 명시**: "최종 프로젝트 UI는 ① 09강 353줄 바닐라 보일러플레이트(권장, 09-09 원칙), ② DayPilot React 템플릿(팀에 프론트 경험자가 있을 때) 중 택1" — 두 단원의 메시지 통일.
  - **09강 보강과 연동**: §3.4의 06강 JS 랩이 도입되면 12-12의 실질 Δ는 +4.0 → 약 +2.0으로 감소.

---

---

## 4. 단원을 가로지르는 구조적 원인과 처방

### 4-A. 선수지식 역전 · 미설명 문법 지도 (Missing Prerequisite Map)

> 4개 샤드의 미설명 선수지식 인벤토리(문제 항목 164건)에서 중복을 합쳐 **핵심 갭 60개**로 정리했습니다. 각 항목에는 "어디에 5분짜리 프라이머(박스 또는 미니 셀)를 넣는가"를 지정했습니다.
> **유형**: 역전 = 설명보다 사용이 먼저 / 미설명 = 어디에서도 정식 설명이 없음 / 원거리 = 마지막으로 배운 지 약 45일 이상 / 은닉 = 코드가 화면에 없음
> **심각도**: 🔴 치명(이 갭 때문에 셀을 이해할 수 없음) · 🟠 높음 · 🟡 중간 · 🟢 낮음
> 샤드별 원본 인벤토리(줄 번호·처방 세부 포함)는 부록 A §5, 부록 B §5, 부록 C §5, 부록 D §4에 원문 그대로 있습니다.

#### (1) Python 언어 기능

| # | 개념 | 최초 사용(강의·셀) | 정식 설명 | 유형·심각도 | **프라이머 삽입 위치** | 프라이머 핵심(3줄 이내) |
|---|---|---|---|---|---|---|
| 1 | `import`/`from … import` | 01-01 셀2 | 01-11 | 역전 🟢 | 01-01 셀2 주석 | "지금은 '강의 도구 상자를 연다'로만 이해" |
| 2 | 타입 힌트 `x: int`, `-> int`, `list[dict] \| None` | 01-08 셀4 | 01-11 | 역전 🟡 | **01-08 첫 셀 위 박스** | "`: int`는 설명용 이름표, 실행에는 영향 없음" |
| 3 | 함수 객체를 값으로(고차 함수) | 01-09 셀4 | 주석 1줄 | 미설명 🟡 | 01-09 셀4 위 | "괄호 없이 쓰면 호출하지 않고 함수 자체를 담음" → 데코레이터의 1단계 |
| 4 | 상속 `class A(B)`, `super()` | 01-10 셀12 | 01-11 브리지 | 역전 🟡 | **01-10 셀11 앞** "상속 3줄 미리보기" | 또는 셀12를 11강 뒤로 이동 |
| 5 | `importlib.util` 동적 임포트 | 01-11 셀6(웹 미수록) → 03-16·04-11·05-13·09-03(6회 복붙) | 없음(10-06 주석 1줄) | 미설명 🟠 | **01-11은 진짜 파일 import로 교체**, 03-16에 "숫자로 시작하는 파일명은 import 불가 → 그래서 importlib" 박스, 이후 `load_course_app()` 헬퍼 | Top 15 A7 |
| 6 | 클로저·`nonlocal`·늦은 바인딩 | 01-11 셀14 / 01-13(B) → **04-06 c9 L27** → 05-03 `make_logger` → 07-06 c3 → 08-10 `_n=name` → 08-16 `@tool` 팩토리 | **06-08 c2(너무 늦음)** | 역전 🔴 | **04-06 c9 앞 12줄 다리 셀**(A4), 07-06·08-10에는 "↩️ 04-06 클로저" 앵커 | `make_counter()` + `nonlocal` → `1 2 3` |
| 7 | `@classmethod` | 01-12(B) / **과정 A는 02-07 셀8** | 웹 툴팁 1줄 | 과정 A 공백 🟠 | **01-11b 브리지** | "인스턴스 없이 클래스 이름으로 부르는 메서드, `cls`를 받음" |
| 8 | 데코레이터 적층 / 인자를 받는 데코레이터 | 02-07 셀8 / 08-03b c11 `@after_model(can_jump_to=[...])` | 없음 | 미설명 🟠 | 01-11b 브리지(적층) · 08-03b-1 훅 지도(인자형) | "아래쪽이 먼저 감싸고 위쪽이 다시 감쌈" / "`@deco(arg)` = 데코레이터를 만들어 주는 함수 호출" |
| 9 | `**dict` 언패킹·`{**a, "k": v}` | 02-09 셀4, 03-13c 셀6 | 없음(05-01은 ✅) | 과정 A 공백 🟡 | 01-11b 브리지 | `{**base, "b": 2}` → `{'a':1,'b':2}` |
| 10 | `time.perf_counter()` | 02-08 셀14, 03-04 셀4/6/8 | 없음 | 과정 A 공백 🟢 | 01-11b 브리지 | "스톱워치 시작·정지 두 번 찍어 빼기" |
| 11 | `getattr(obj, name, default)` / `or 0` | 02-05 셀4, 04-01 c5 | 02-08 웹 | 역전 🟡 | 02-05 1줄 박스 | "속성이 없거나 None이면 기본값" |
| 12 | `any()/all()` + 제너레이터 식, `next(gen, default)`, 중첩 `all(any(...))` | 01-15·02-04 / 03-13 셀8 / 04-02 c5 / 05-07 c13 / 08-03b c11 | 없음 | 미설명 🟡 | **01-07 컴프리헨션 절 박스** | "대괄호 대신 괄호 = 하나씩 계산", `next(...)` = "조건에 맞는 첫 원소" |
| 13 | **정규식 계단**(앵커·그룹·비탐욕·lookaround·비캡처·알터네이션·한글 범위·`re.escape`·`fullmatch`·`match(pos)`) | 01-11 → 02-06 → 03-05 → 03-07 → 03-12 → 03-13b → 04-01/02 → **06-05(9줄)** → 12-09 | 01-11 브리지 2줄뿐 | 체계적 설명 부재 🔴 | **02-06 직전 "정규식 30분 미니 레슨"**(앵커·문자 클래스·수량자·그룹·비탐욕·`findall` 6개 + regex101 사용법), 04-02 lookaround 워밍업, 06-05 3단 노출 | 샤드 1 §7-1, 샤드 2 C-16 |
| 14 | `collections.Counter`, `math.log` | 03-13b 셀4 | 없음 | 미설명 🟡 | 13b 셀4 앞 BM25 손계산 | Top 15 A5 |
| 15 | **`yield`·제너레이터·`@contextmanager`** | **07-06 c7**(Part A 0건) → 09-03 lifespan → 09-04 SSE → 12-05 fixture | **없음** | 미설명 🔴 | **07-06 "뚜껑 열기" 프라이머**(S6), `00_python_bridge.ipynb`, 09-03 "일반 제너레이터 3줄", 12-05 "fixture = lifespan 모양" | `borrow_umbrella()` 예제 |
| 16 | `@dataclass`, `field(default_factory)`, `frozen=True` | 01-11 → **08-08 c11, 08-16 c1**(약 60일 공백) | Unit 01 | 원거리 🟠 | 08-08 5절·08-16 c1 위 3줄 프라이머 | "리스트·딕셔너리 기본값은 반드시 `default_factory`로" |
| 17 | `Generic[T]`(`ToolRuntime[Ctx]`)·`tuple[str, ...]`·유니온 인자 | 04-06 c11 / 08-08 c11 | 없음 | 미설명 🟠 | 08-08 5절 앞 3줄, 04-06 c11은 타입을 하나로 통일 | "`X[T]` = 'T를 담는 X', `list[str]`와 같은 문법" |
| 18 | `typing_extensions.TypedDict` vs `typing.TypedDict` | 05-01 c3 | 없음 | 미설명 🟢 | 05-01 주석 | "구버전 호환·LangGraph 권장" |
| 19 | 덕 타이핑(프로토콜) | 11-01 `client=trace_collector`, 11-07 | 없음 | 미설명 🟠 | **11-01 덕타이핑 박스**(A2) | `PrintingClient` 10줄 |
| 20 | f-string 리터럴 중괄호 `{{}}` + `sql.SQL.format` | 12-11 L100 | 없음 | 미설명 🟡 | 12-11 2단계 그림 | "f-string이 먼저 `{{}}`→`{}`, 그 `{}`를 psycopg가 식별자로 안전하게 채움" |
| 21 | 코드 속 문자열 코드(삼중 따옴표 소스) | 10B-02 c1 | 없음 | 미설명 🟠 | 소스를 실제 파일로 분리(제거) | — |
| 22 | `StrEnum`, `zoneinfo.ZoneInfo` | 12-05 L277 | 주석 1줄 | 과정 첫 등장 🟢 | 12-05 주석 2줄 | — |
| 23 | 괄호 다중 `with (...)`(3.10+) | 09-02 L156, 앱 L1135 | 없음 | 미설명 🟢 | 09-02 주석 | — |
| 24 | `subprocess.run`, `sys.executable`, `TemporaryDirectory().cleanup()` | 01-14 셀2 | 없음 | 미설명 🟡 | **01-14 셀2 아래 `run_git` 줄별 해설 6줄** + 터미널 정본 대응표 | "`subprocess.run` = 파이썬이 대신 터미널에 명령을 쳐 줌" |

#### (2) 비동기(Async)

| # | 개념 | 최초 사용 | 정식 설명 | 유형·심각도 | **프라이머 삽입 위치** | 핵심 |
|---|---|---|---|---|---|---|
| 25 | **`async`/`await`** | **03-15 c9 L416**(최상위 `await`) | **04-05** | 역전 🔴 | **03-15를 동기 API로 교체**(S5). 유지한다면 6줄 브리지 + 01-11 파일명 정정 | "`async def` = 기다릴 수 있는 함수, `await` = 여기서 양보" |
| 26 | 주피터 최상위 `await` vs `asyncio.run` | 03-15, 04-05, 07-06 c3, 08-03b c7, 09-03 L94 | 없음 | 미설명 🟡 | **04-05 박스 1회 + 이후 앵커** | "노트북은 이미 이벤트 루프 안 → `.py`에서는 `asyncio.run(main())`" |
| 27 | `async with`·`gather`·`create_task`·`Semaphore` | 04-05 → 07-06 c3 → 08-03b c7 → 08-09 3중 `async with` | 04-05(Semaphore는 비유만) | 원거리 🟠 | 04-05 Semaphore 8×2 시각화 셀, 08-03b-1 "↩️ 04-05/06" 복습 박스, 08-09 3단 상자 그림 | "들어갈 때 획득, 나올 때 반납을 자동으로" |
| 28 | async 안 `time.sleep` 금지 → **06-01/02/03에서 다시 사용** | 06-01 c11·c15, 06-02 c9, 06-03 c11 (4곳 확인) | 04-05 | 모순 🟡 | 4곳을 `await asyncio.sleep(1.5)`로 + "04-05에서 배운 대로" 주석 | Wave 1 · P0-B ① |
| 29 | 비동기 제너레이터(SSE 생산자) | 09-04에서 필요 → 09-07 L244에서 첫 등장 | 없음 | 역전 🟠 | **09-04 1절 SSE 생산자 12줄**(A3) | — |
| 30 | 코루틴 1회용성 + `lambda` 재실행 팩토리 + `return_exceptions` | 04-06 c9 | 04-05 c7 일부 | 연결 단절 🟡 | 04-05 끝 "gather 실패 예고" 셀 | — |

#### (3) 타이핑 · Pydantic · LangGraph 상태

| # | 개념 | 최초 사용 | 정식 설명 | 유형·심각도 | **프라이머 삽입 위치** | 핵심 |
|---|---|---|---|---|---|---|
| 31 | Pydantic `mode="before"/"after"`·문자열 전방 참조·`x or None` | 02-07 셀8 | 없음 | 미설명 🟡 | **02-07 검증 파이프라인 그림** | `원시 입력 → [before] → 타입 변환 → [after] → 완성 객체` |
| 32 | `model_copy(update=)`, `Field(ge,le)`, `model_validator`, `ValidationError.errors()` | 04-02 c9, 04-03, 08-15 c3 | 부분 | 미설명 🟡 | 각 셀 1줄 팁 | "원본은 그대로, 일부 필드만 바꾼 복사본" |
| 33 | 리듀서 호출 시점 · **초기 입력도 리듀서 통과** · **병렬 노드 동시 쓰기 시 리듀서 필수** | 05-03 이후 전 강의 | 없음 | 미설명 🟠 | **05-03 시퀀스 다이어그램 + 6줄 실험 + 15줄 병렬 심화 셀** | 샤드 2 C-07 |
| 34 | `RunnableConfig` 자동 주입 / 노드 시그니처 `(state, config, *, store)` | 05-05 c3 L16 / 08-08 c5 | 주석 1줄 / html L179 1문장 | 설명 부족 🟡 | 05-05·08-08 1줄 팁 | "매개변수 이름·타입이 맞으면 엔진이 넣어 줌(의존성 주입), `*` 뒤는 키워드 전용" |

#### (4) LangChain · LangGraph · LangSmith 프레임워크

| # | 개념 | 최초 사용 | 정식 설명 | 유형·심각도 | **프라이머 삽입 위치** | 핵심 |
|---|---|---|---|---|---|---|
| 35 | `client.responses.create(instructions, temperature, max_output_tokens)` | **02-02 c6** | 02-03 | 역전 🟠 | 02-02 셀2 위 "주문서 양식으로만 보세요" 박스 또는 셀 이동 | 샤드 1 C4 |
| 36 | dict → `RunnableParallel` 자동 변환 | **03-03 셀14** | 03-04 셀12 | 역전 🟡 | 03-03 셀14 위 안내 1줄 또는 셀 이동 | 샤드 1 C10 |
| 37 | `.assign()` 연쇄의 보이지 않는 dict | 03-11 셀12 | 웹 3단계 해설 | 추상화 🟡 | 03-11 셀12 앞 장난감 `.assign` 셀 + `peek` tap | 샤드 1 C15 |
| 38 | LangSmith Trace·`@traceable`·질의 재작성 | 03-15 c9 / 03-16 앱 / 03-16 앱 L218 | U06-01 / U06-01 / U05-11 | 역전 🟠 | 03-15 주제 분리, 03-16 "앱 지도" 표에 "(Unit 05-11·06 예고)" 표시 | 샤드 1 C21·C22 |
| 39 | **원시 SDK ↔ LangChain 전환**(U03→U04→U05) | 04-01 c3 / 05-02 c11 | 없음(05-00 비교표만) | 패러다임 스윙 🟡 | **04-01 첫머리 5줄 대응표** + 05-02 md 3줄 | `ChatOpenAI.invoke ↔ responses.create`, `with_structured_output ↔ responses.parse(text_format=)` |
| 40 | `@tool`·`bind_tools`·`ToolNode`·`tools_condition`·`ToolMessage` | **05-07 c11** | 08-01 | 역전 🔴 | **05-07 도구 없는 HITL 워밍업 + 도구 호출 3줄 요약** | A1 |
| 41 | **"미들웨어" 개념·훅 6종·`(request, handler)` 양파 모델** | **08-03 c9** | **없음** | 미설명 🔴 | **08-03 2-2절 앞 / unit-08 index "미들웨어 훅 지도"** | S1 |
| 42 | `response_format`→`structured_response`, `request.override` | 08-03b c3·c5 | 없음 | 미설명 🟠 | 08-03b-1 3줄 프라이머 + 훅 지도 ③ | — |
| 43 | `@tool` 서브에이전트 위임 / `TodoListMiddleware` / `jump_to`·역순 실행 | **08-03b c9·c11** | 08-11 / **Unit 10B** / 08-14 | 역전 🔴 | **옵션 A 재배치**(08-12b·08-15) 또는 "10B 예고" 콜아웃 | S1 |
| 44 | 신원 주입 3방식(`config`+`InjectedStore` / 노드 시그니처 / `context_schema`+`ToolRuntime`) | 08-07 c7 / 08-08 c5 / 08-08 c11 | 판정 없음 | API 변동 🟠 | **08-08 5절 앞 "신원 주입 판정표"**(정본 = `context_schema`) | 샤드 3 §4-8 |
| 45 | `Command(goto, update, graph=Command.PARENT)`·서브그래프를 노드로 | 08-11 c11 | 없음 | 미설명 🟠 | 08-11 부모·자식 다이어그램 + "왜 메시지를 통째로" 박스 | 샤드 3 §4-10 |
| 46 | **`BaseChatModel` 서브클래싱 / `GenericFakeChatModel`** | **10-04 c1** → 11-04 c4 / 08-16 c1·10B-03 L327(가장 쉬운 방식이 가장 늦음) | 없음(10B-03만 ○) | 미설명 🔴 | **10-04 1절 앞 "가짜 모델 최소형 6줄"** + `langchain_lecture.fakes` | S3 |
| 47 | LangSmith 로컬 폴백 몽키패치(`_ls_ctx._GLOBAL_TRACING_ENABLED`), 자체 DSL 파서 | 06-01 c1 이후 전부 | **고지 0건** | 은닉 🟠 | **06-01 "추적 모드: ☁️ 클라우드 / 💻 로컬" 출력 1줄 + HTML 주의 박스** | 샤드 2 C-13 |
| 48 | 평가 게이트 알고리즘(`evaluate_dev_gate` ~95줄) | 06-09 c11 호출만 | `eval_utils.py:1711-1805` 은닉 | 은닉 🟠 | 06-09에 30~40줄 `mini_gate` 직접 구현 | 샤드 2 C-18 |
| 49 | OpenTelemetry Provider/Processor/Exporter, `configure_trace_policy` 전역 상태 | 11-01 L558 | 없음 | 미설명 🟠 | 11-01 OTel 3단 그림 + 13줄 브리지 | A2 |

#### (5) SQL · PostgreSQL

| # | 개념 | 최초 사용 | 정식 설명 | 유형·심각도 | **프라이머 삽입 위치** | 핵심 |
|---|---|---|---|---|---|---|
| 50 | `with conn.transaction()`, `%s` 바인딩, `RETURNING`, `JOIN`/`GROUP BY`/`CASE` | **07-01 c3·c5·c7·c11**(`conn.transaction` 6회) | 07-03/04/05 | 역전 🟠 | **07-01 "🔮 [05강에서 해부]" 마법 주문 표시**, c3 카탈로그 쿼리는 헬퍼로 숨김 | 샤드 3 §4-1 |
| 51 | **부분 고유 인덱스**(`CREATE UNIQUE INDEX ... WHERE`) | 07-01(이름만) → **11-04**(위반 장면) | DDL은 `post_mid_db.py:96-103`에만 | 은닉·원거리 🔴 | **07-01 또는 07-05에 15줄 위반 실험**, 11-04 1절 DDL 게재(S4) | REJECTED는 여러 건 OK, 활성 2건째 ❌ |
| 52 | `FOR UPDATE` 동시성 / `pg_try_advisory_lock` | 07-05 c9(순차라 재현 안 됨) → 09-04 앱 L859·L1329 → 10-04 | 07-05 설명만 | 오개념 🟠 | **07-05 `lock_timeout` 20줄 실험**, 09-04 "3중 락 분해 실험" | S6, A3 |
| 53 | `pg_dump`/`pg_restore`, `REPEATABLE READ READ ONLY`, 바이너리 `COPY`, `setval` | 10-04 | 문자열 출력만 | 미실행 🟡 | 10-04 실물 경로 + 실패 우선 2셀 | S3 |
| 54 | `search_path` URI 옵션, `ON CONFLICT DO NOTHING`, ISO 날짜 문자열 비교 | 09-02 숨김 c1 / 09-05 앱 L675 / 05-09 c6 L20 | 없음 / 없음 / 주석 1줄 | 미설명 🟡 | 09-02 승격, 05-09 진리표 6줄 | `"2026" < "2026-09"`이 `True`인 함정 |

#### (6) FastAPI · HTTP · JS · React · Node · Docker · CI · Test

| # | 개념 | 최초 사용 | 정식 설명 | 유형·심각도 | **프라이머 삽입 위치** | 핵심 |
|---|---|---|---|---|---|---|
| 55 | **FastAPI 라우트·경로/바디 파라미터·`uvicorn`·`/docs`·422** | 09-00 미리보기, **09-03 L94** | **없음(Hello World 부재)** | 미설명 🔴 | **09-03 맨 앞 "FastAPI 0→1" 40분**(A3) | `step0_hello.py` |
| 56 | `Depends`·`Header(alias)` 정의 / `exception_handler`·`CORSMiddleware`·`Annotated[...,Depends()]` | 09-05 / 12-11 L227 | 정의 미노출 / U09에 없던 관용구 | 은닉 🟡 | 09-05에 `require_user_session` 정의 게재, **12-11 "U09 ↔ DayPilot 관용구 대응표"** | — |
| 57 | **JS 기초**(`const/let`·화살표·템플릿 리터럴·구조분해·`fetch`·DOM `getElementById`·`addEventListener`) | 09-06(JS 0줄) → **09-07 L80 출력 발췌** → 12-12 L44 전제 | **없음** | 미설명 🔴 | **09-06 실제 JS 30분 랩 + 09-07 앞 "JS 문법 10개 카드"**(S7) | `lab06.html` |
| 58 | **React/TSX·훅·props·TS 제네릭·`??`·`import.meta.env`·Node/npm/Vite** | **12-12 L42·L123·L187**, Node는 12-07 L113 괄호 주석 | 5행 사전, Node 설치 단계 0 | 미설명 🔴 | **12-12 0단계 환경 박스 + TSX 10줄 사전 + 한 컴포넌트 정독**, 12-07에 Node 설치 각주 | 부록 D App C 체크리스트 |
| 59 | **Docker 컨테이너·쉘 기초·Dockerfile/compose/workflow 원문·SSH/EC2/Nginx** | **09-00 L203**(Docker 학습 전) / 10-01 이후 쉘 전제 / 10-02·03·08 원문 미노출 / 10-06 | U10-02/03 / 없음 / 파서 출력만 / 명령만 | 역전·은닉 🟠 | 09-00 "compose 한 줄만" 각주, **10-01 쉘 기초 15분 박스**, 10-02/03/08 1절 "원문 정독 + 줄별 주석", 10-06 "EC2 0→배포 12단계" | 샤드 4 §3.5·§3.7 |
| 60 | **pytest**(`def test_`·fixture·`yield`·`@pytest.mark.asyncio`·`conftest.py`·`parametrize`) | **12-03 템플릿(43일차)** → 10B-02 문자열 → 10-07(0줄) → **12-05 L206 첫 fixture** → 12-06 | 없음 | 역전 🔴 | **43일차: `smoke_rag.py` 대체 또는 12-03 pytest 15분 블록**, **10-07 1절 앞 "pytest 3단계 다리"**(순수 함수 → fixture → async) + `conftest.py` 전문 게재 | 샤드 4 §3.8 |
| (보) | pandas `DataFrame`·named agg·`~mask` / numpy `@`·`axis` / `base64`·`BytesIO` / KV 캐시 / 스레드 풀 | 02-09 셀4·06-04 c3 / 03-08 셀6 / 03-14b / 02-09 셀15 / 03-04 셀6 | 부분 | 🟡 | 02-09 워밍업 1셀, 03-08 numpy 박스를 셀6 직전으로, 14b 바이트 3줄, KV 캐시는 삭제하거나 풀이 1줄, 스레드 풀 비유 1줄 | 샤드 1 §5 |

#### (7) 프라이머 배치 요약 — "어느 강의에 어떤 5분 박스를 넣는가"

| 삽입 강의 | 넣을 프라이머 묶음 | 막는 갭 # |
|---|---|---|
| 01-07 / 01-08 / 01-09 / 01-10 | 제너레이터 식 박스 / 타입 힌트 이름표 / 함수 = 값 / 상속 3줄 | 2, 3, 4, 12 |
| **01-11b 브리지** | 데코레이터 3단계 + `@classmethod` + 적층 + `**dict` + `perf_counter` + `getattr` (+ async 6줄) | 7~11, 25 |
| 01-14 | `run_git` 해설 + 터미널 정본 대응표 | 24 |
| **02-06 직전** | 정규식 30분 미니 레슨 | 13 |
| 02-02 / 02-07 / 03-03 / 03-11 | API 주문서 박스 / 검증 파이프라인 그림 / dict→Parallel 안내 / `.assign` 장난감 | 31, 35, 36, 37 |
| 03-13b / 03-15 | BM25 손계산 / 동기 API 교체 | 14, 25, 38 |
| **04-01** | SDK ↔ LangChain 대응표 | 39 |
| 04-05 / **04-06** | 최상위 `await` 박스·Semaphore 시각화 / **클로저 다리** | 6, 26, 27, 30 |
| 05-03 / 05-05 / **05-07** / 05-09 | 리듀서 시점·병렬 필수 / `RunnableConfig` / **도구 없는 HITL** / ISO 진리표 | 33, 34, 40, 54 |
| 06-01 / 06-03 / 06-05 / 06-09 | 추적 모드 고지 / 인용 계약 1쪽 요약 / 화이트리스트 3단 / `mini_gate` | 13, 47, 48 |
| **07-01 / 07-05 / 07-06 · `reading-guide` L54** | 🔮 표시·부분 인덱스 실험 / `lock_timeout` / **뚜껑 열기** · 후반부 브리지 6종 | 15, 50~52 |
| **08-03 / 08-03b-1** / 08-08 / 08-11 / 08-16 | **미들웨어 훅 지도** / 신원 주입 판정표·dataclass·Generic / 부모·자식 그래프 / 가짜 모델 해설 | 16, 17, 41~45 |
| **09-03 / 09-04 / 09-06 / 09-07** | **FastAPI 0→1** / **SSE 생산자 12줄** / **JS 랩** / **JS 카드 10장** | 15, 29, 55, 57 |
| 10-01 / **10-04** / **10-07** | 쉘 기초 / **가짜 모델 최소형** / **pytest 3단계 다리** | 46, 59, 60 |
| 11-01 | 덕타이핑 박스 + OTel 3단 | 19, 49 |
| **12-01~04 / 12-05 / 12-11 / 12-12** | **🌱 가드·43일차 탭·pytest 대체** / 복습 카드·fixture 연결 / 관용구 대응표 / **React 읽기 가이드** | 20, 56, 58, 60 |

### 4-B. 과밀 코드 셀(Wall-of-Code) 분해 명세표 — 132개 노트북 전수 · ≥60줄 128셀

> **계측**: `notebooks/unit-*/*.ipynb` 132개 전체를 같은 스크립트로 다시 쟀습니다. 셀 줄 수는 `''.join(source).splitlines()` 길이(빈 줄·주석 포함)입니다. 샤드 4는 HTML `<pre>` 기준으로 쟀기 때문에 일부 수치가 다릅니다(예: 09-01 nb 282줄 vs HTML 173줄).
> **집계**: ≥60줄 **128셀**(U01 1 · U02 1 · U03 8 · U04 14 · U05 11 · U06 15 · U07 2 · **U08 35** · U09 7 · U10 6 · U10B 6 · U11 22) · ≥55줄 155셀 · **≥100줄 34셀**. Unit 12는 노트북이 없고 HTML 코드 블록 중 ≥60줄은 3개(12-05 L277 67줄, 12-06 L94 61줄·L170 61줄)입니다(부록 D §5 #49~54).
> **분해 공통 원칙**(5개 샤드 원칙을 통합 — 모든 행에 적용)
> 1. **한 셀 = 한 질문**: 셀 첫 줄 주석은 "이 셀이 답하는 질문"으로 씁니다. 목표는 셀당 ≤ 40줄, 개념 1개입니다.
> 2. **정의 셀과 실행 셀 분리**: 정의 셀 끝에는 API 없는 미니 테스트 1~2줄, 실행 셀에는 호출과 관찰만 둡니다.
> 3. **데이터는 파일로**: 15줄 이상의 평가셋·리터럴 데이터는 `data/` JSON으로 옮깁니다(D형 셀은 비용이 가장 적게 들고 효과가 큽니다).
> 4. **재선언은 import로**: 2개 이상 노트북에 다시 나오는 코드는 공용 모듈로 옮깁니다(`crag_lab`·`workflow_lab`·`retrieval_metrics`·`fakes`·`gate_lab`, Wave 0). "처음 등장할 때만 전체 코드, 이후엔 import + 변경분(diff)".
> 5. **실 LLM 출력에는 `soft_check`**: `def soft_check(cond, msg): print(("✅ " if cond else "⚠️ [LLM 변동 가능] ") + msg)` 후 셀 끝에 일치율 n/N을 출력합니다. 하드 `assert`는 결정론적 로직에만 씁니다.
> 6. **숨김 셀 제로**: HTML이 참조하는 정의는 최소한 `<details>`로라도 HTML에 존재해야 합니다(현재 602줄이 숨어 있음).
> 7. **웹 미수록 제로**: ≥55줄인데 웹 교재에 없는 셀 13개(Unit 04~06)는 접이식 전체 코드와 핵심 20줄 발췌로 수록합니다.
>
> **우선순위**: **P0** = Top 15 절벽 셀 또는 오개념·누수 셀 / P1 = 복붙·숨김·데이터 벽 / P2 = 마감 품질. "근거"는 샤드 원문 위치입니다(샤드1~4 = 부록 A~D 및 §3 원문 블록).


#### Unit 01 — ≥60줄 1셀 (≥100줄 0셀)

| # | 노트북 파일 | 셀 | 줄 | 내용(병목) | 분해 명세 (Step-by-step) | 우선 | 근거 |
|---|---|---|---:|---|---|---|---|
| 1 | `notebooks/unit-01/13_track_b_adapter_decorator_refactoring.ipynb` | `01-13 nb c3` (셀4) | 68 | dataclass·Protocol·외부 API 2종·어댑터 2종·통일 루프 | 4셀: ① `KitchenTicket`·`OrderAdapter` 규격만 정의→빈 규격 출력 ② 두 API 원본 응답 `print` 관찰 ③ `DeliveryAppAdapter` 1건 변환 ④ `StoreKioskAdapter`+`for ad in adapters` 통일 루프 | P1 | 샤드1 C2-3 |

#### Unit 02 — ≥60줄 1셀 (≥100줄 0셀)

| # | 노트북 파일 | 셀 | 줄 | 내용(병목) | 분해 명세 (Step-by-step) | 우선 | 근거 |
|---|---|---|---:|---|---|---|---|
| 2 | `notebooks/unit-02/06_fewshot_prompting.ipynb` | `02-06 nb c3` (셀4) | 63 | 정규식 컴파일·검증기·지시문 조립·데이터·API 이중 루프·실 LLM `assert` | 워밍업(정규식 3단계 `re.match` 3줄)+3셀: ① 정규식+`validate_ticket_format`+API 없는 단위테스트 4개 ② 0/1/3-shot 지시문 문자열 `print` ③ API 루프(`assert ok`→`passed += ok` 집계) | P0(assert)·P1 | 샤드1 C5 |

#### Unit 03 — ≥60줄 8셀 (≥100줄 0셀)

| # | 노트북 파일 | 셀 | 줄 | 내용(병목) | 분해 명세 (Step-by-step) | 우선 | 근거 |
|---|---|---|---:|---|---|---|---|
| 3 | `notebooks/unit-03/07_page_boundary_chunking_lab.ipynb` | `03-07 nb c9` (셀10) | 62 | 격자 8조합×2방식×3분류 실험 함수+반례 단언 | 장난감 문서 워밍업(20자, `\n\n` vs `\n`)+4셀: ① size=340/overlap=120 단일 실행·판정 ② B-2 격자 ③ B-1 비교 ④ 반례 점검. `neg_chunks[5]`·`==340` 하드코딩→`next(...)` 탐색형 | P1 | 샤드1 C12 |
| 4 | `notebooks/unit-03/13b_hybrid_search_bm25_and_rrf.ipynb` | `03-13b nb c9` (셀10) | 81 | 평가셋 8문항 데이터(~55줄)+지표 함수 재정의 | 평가셋→`data/eval/hybrid_eval_set.json`, 지표→`langchain_lecture.retrieval_metrics` import → 로드+무결성 검사 ~10줄 | P1 | 샤드1 C17-4 |
| 5 | `notebooks/unit-03/13c_contextual_retrieval_chunk_enrichment.ipynb` | `03-13c nb c1` (셀2) | 69 | imports 13줄+코퍼스 사양+머리글 정제+병합·청킹 루프 | 3셀: ① 코퍼스 사양 표 ② 정제 함수+단위테스트 ③ 병합·청킹 | P1 | 샤드1 C18-2 |
| 6 | `notebooks/unit-03/13c_contextual_retrieval_chunk_enrichment.ipynb` | `03-13c nb c11` (셀12) | 89 | 평가셋 8문항+`find_chunk_id`+`eval_mode`+lambda 4모드+단언 | 평가셋 JSON 분리+공용 평가 함수 → 25줄 실행 셀 1개+결과 해석 셀 1개 | P1 | 샤드1 C18-4 |
| 7 | `notebooks/unit-03/14_reranking_with_flashrank.ipynb` | `03-14 nb c3` (셀4) | 61 | 지표 함수 6종 3번째 재정의+Ranker+재정렬 함수+색인 | 지표 import 1줄 → ① 재정렬 함수 셀 ② 색인 셀(합계 ~25줄) | P1 | 샤드1 C19-3 |
| 8 | `notebooks/unit-03/14b_multimodal_vision_pdf_table_chart_rag.ipynb` | `03-14b nb c5` (셀6) | 80 | Pydantic 3종(중첩 List)+base64·Data URI+4단 중첩 멀티모달 입력+API+표 조립+단언 | 바이트 워밍업 3줄+5셀: ① 스키마 3종 ② Data URI(앞 60자만 출력) ③ 입력 리스트 구조 `json.dumps[:300]` ④ API 호출 ⑤ Markdown 표 조립·단언 | P1 | 샤드1 C20-2 |
| 9 | `notebooks/unit-03/14b_multimodal_vision_pdf_table_chart_rag.ipynb` | `03-14b nb c7` (셀8) | 84 | 페이지 로더 함수+차트 Doc+표 Doc+로딩 2회 | 3셀: ① 로더 헬퍼 ② 차트 Document ③ 표 Document+코퍼스 구성 | P1 | 샤드1 C20-3 |
| 10 | `notebooks/unit-03/15_three_caches_and_first_trace.ipynb` | `03-15 nb c9` (셀10) | 84 | LangSmith 세션+색인+LCEL 체인+`tracing_context`+**최상위 `await` 폴링**+출력 | 동기 `Client().list_runs(...)`로 교체+`fetch_trace_tree(run_id, retries=8)` 헬퍼화 → 5셀: 색인/체인/추적 실행/Trace 조회(헬퍼)/결과 해석 | **P0** | 샤드1 C21 |

#### Unit 04 — ≥60줄 14셀 (≥100줄 6셀)

| # | 노트북 파일 | 셀 | 줄 | 내용(병목) | 분해 명세 (Step-by-step) | 우선 | 근거 |
|---|---|---|---:|---|---|---|---|
| 11 | `notebooks/unit-04/01_single_call_vs_prompt_chaining.ipynb` | `04-01 nb c11` (셀12) | 66 | `step2_write`+`step3_kakao_summary`+`run_two_step_chain`+3회 루프 | 3셀: ① `step2_write`(20) ② `step3_kakao_summary`(15) ③ 체인 함수+3회 루프(30) | P2 | 샤드2 §6-1 #1 |
| 12 | `notebooks/unit-04/02_chaining_intermediate_debugging.ipynb` | `04-02 nb c5` (셀6) | **107** | lookaround 경계 함수+극성 감사기(`split("|")`)+`ExpectedAuditSpec`+감사+메타테스트 | 워밍업(`SPRING` vs `SPRING(?![0-9])`, `re.escape`) 10줄 → ① `contains_exact_token`+반례(20) ② `check_policy_direction`(리스트의 리스트로 `split("|")` 제거, 25) ③ 스펙·감사·메타테스트(45) | P1 | 샤드2 C-02 |
| 13 | `notebooks/unit-04/02_chaining_intermediate_debugging.ipynb` | `04-02 nb c7` (셀8) | 86 | 01강 스키마·함수 **개명 재선언**+`run_prompt_chain` (~70% 복붙) | 01강 이름 유지·공용 모듈 import → `run_prompt_chain`만(25). `RAW_REQUEST` 문의번호 삭제를 주석으로 명시 | P1 | 샤드2 C-02 |
| 14 | `notebooks/unit-04/04_routing_clarification_and_dispatch.ipynb` | `04-04 nb c3` (셀4) | **115** | 03강 스키마/지시문 복붙(~60%)+`compute_missing_info` | 03강 import → `_has_value`+`compute_missing_info`+로컬 assert(45) | P1 | 샤드2 §6-1 #4 |
| 15 | `notebooks/unit-04/04_routing_clarification_and_dispatch.ipynb` | `04-04 nb c5` (셀6) | 96 | 거의 동일한 핸들러 4개(자기복제 ~50%) | `make_handler(role_instructions)` 팩토리(15)+`HANDLER_SPECS` dict(20)+`handle_clarification`(25) | P1 | 샤드2 §6-1 #5 |
| 16 | `notebooks/unit-04/06_parallelization_and_partial_retry.ipynb` | `04-06 nb c3` (셀4) | 93 | 비동기 검토 워커 3종 복제(웹 미수록) | `REVIEW_SPECS` dict+단일 `async def review()`(35)+`with_fault(fn, fail=True)` 래퍼(10). 웹 교재 수록 | P1 | 샤드2 C-03-5 |
| 17 | `notebooks/unit-04/06_parallelization_and_partial_retry.ipynb` | `04-06 nb c9` (셀10) | **114** | 클로저 `tracked_*`+코루틴 사전 생성+`gather(return_exceptions)`+백오프+lambda 재실행 팩토리 | [9-0] 클로저 다리(12) → [9-1] `compute_backoff_delay` 관찰(10) → [9-2] `make_tracked` 팩토리 1차 병렬·분류(35) → [9-3] 실패분만 재시도·assert(40) | **P0** | 샤드2 C-03-4 |
| 18 | `notebooks/unit-04/06_parallelization_and_partial_retry.ipynb` | `04-06 nb c11` (셀12) | **112** | `aggregate_reviews`+유니온 타입 인자+회귀 테스트 4종+실 LLM 6회 | 4셀: ① 집계기(45, 인자 `dict[str,str]` 하나로 통일) ② 리포트(10) ③ 오프라인 테스트 4종(30) ④ 영구 실패 실호출(15, 선택) | P1 | 샤드2 C-03-6 |
| 19 | `notebooks/unit-04/08_workers_execution_and_synthesis.ipynb` | `04-08 nb c5` (셀6) | 71 | `run_worker`+`synthesize_results` | 3셀: ① `run_worker`(30) ② `format_blocks()` 헬퍼(15) ③ `synthesize_results`(25) | P1 | 샤드2 §6-1 #9 |
| 20 | `notebooks/unit-04/09_evaluator_optimizer_loop.ipynb` | `04-09 nb c5` (셀6) | 64 | 하드 규칙+LLM 채점+오버라이드 | 2셀: ① `hard_checks(draft, …)`(25) ② LLM 채점+오버라이드(35) | P2 | 샤드2 §6-1 #11 |
| 21 | `notebooks/unit-04/10_stopping_conditions_and_guardrails.ipynb` | `04-10 nb c3` (셀4) | **191** | 09강 **개명 재작성**(~58%)+9-파라미터 `run_guarded_optimizer`+`min(score,60)` 클램프 | 09강 이름 유지+`with_usage` 계측 래퍼(25) → 골격 `PASS/MAX_ITERS`(40) → `+NO_IMPROVEMENT` diff(10) → `+토큰 예산` diff(10). `validate_constraints`는 0번 셀로 | **P0** | 샤드2 C-05 |
| 22 | `notebooks/unit-04/10_stopping_conditions_and_guardrails.ipynb` | `04-10 nb c5` (셀6) | 69 | 시나리오 4개 실행+4개 stop_reason assert | `SCENARIOS` 리스트+루프(30) / 출력·soft_check(20) | P1 | 샤드2 §6-1 #13 |
| 23 | `notebooks/unit-04/11_streamlit_workflow_inspector.ipynb` | `04-11 nb c3` (셀4) | 78 | 트레이스 스키마+신호 점검+최초 누락 탐지(~45%) | 3셀: 스키마(20, 앱 `StepRecord`로 통일) / 신호 점검(앱에서 import) / 최초 누락 탐지(15) | P2 | 샤드2 §6-1 #14 |
| 24 | `notebooks/unit-04/11_streamlit_workflow_inspector.ipynb` | `04-11 nb c5` (셀6) | **113** | 3단계 트레이스 체인(웹 미수록) | `record_step(...)` 헬퍼(20)로 단계당 8줄 → 체인 함수 40 + 실행 20 | P1 | 샤드2 §6-1 #15 |

#### Unit 05 — ≥60줄 11셀 (≥100줄 4셀)

| # | 노트북 파일 | 셀 | 줄 | 내용(병목) | 분해 명세 (Step-by-step) | 우선 | 근거 |
|---|---|---|---:|---|---|---|---|
| 25 | `notebooks/unit-05/04_conditional_edges.ipynb` | `05-04 nb c3` (셀4) | 61 | 노드 2개+라우터+조건부 간선+Mermaid | 2셀: 노드(25) / 라우터+간선+Mermaid(30) | P2 | 샤드2 §6-2 #17 |
| 26 | `notebooks/unit-05/04_conditional_edges.ipynb` | `05-04 nb c7` (셀8) | 91 | 분류 스키마+노드+정적 핸들러 3+라우터+빌드 | 3셀: 스키마+노드(35) / 핸들러 3개(20) / 라우터+빌드(30) | P2 | 샤드2 §6-2 #18 |
| 27 | `notebooks/unit-05/05_loops_and_termination.ipynb` | `05-05 nb c5` (셀6) | **125** | 10필드 State+프롬프트 2+노드 3+**이중 판정** 라우터+빌드 | 3셀: State+프롬프트(35) / 노드 3개, `next_action` 상태 기록(55) / 빌드+Mermaid(20) + `make_init(**overrides)` 헬퍼 | **P0** | 샤드2 C-08 |
| 28 | `notebooks/unit-05/07_checkpointer_and_threads.ipynb` | `05-07 nb c11` (셀12) | 85 | `@tool`·`bind_tools`·`ToolNode`·`tools_condition`(U08 선사용)+`interrupt_before`+재개 | **도구 없는 HITL 워밍업(20) 선행** → 도구 정의(25) / 그래프+중단(25) / 재개(15) + 거절 경로 셀(12, `update_state`+`ToolMessage`) | **P0** | 샤드2 C-09 |
| 29 | `notebooks/unit-05/09_target_resolution_and_metadata.ipynb` | `05-09 nb c10` (셀11) | 68 | 9필드 State+`build_chroma_filter` 4분기+노드 2 | 2셀: `build_chroma_filter`+4입력 출력 표(25, LLM 0) / 노드 2개+빌드(40) | P1 | 샤드2 C-10 |
| 30 | `notebooks/unit-05/10_evidence_grading_node.ipynb` | `05-10 nb c4` (셀5) | 75 | 09강 `resolve_target_version` **중첩 삼항식 재작성**+스키마+14필드 State(~60%) | `crag_lab` import → 신규 스키마 2개+State(30) | **P0** | 샤드2 C-11 |
| 31 | `notebooks/unit-05/10_evidence_grading_node.ipynb` | `05-10 nb c6` (셀7) | **158** | LCEL 체인 3+`analyze_target`+필터 OFF 검색+`grade_docs_node` | 4셀: 체인 3개(각 샘플 invoke, 50) / `grade_one_doc` 순수 헬퍼(30) / `grade_docs_node` 루프+2단계(35) / 빌드(15). 필터 OFF 이유 md 박스 | **P0** | 샤드2 C-11 |
| 32 | `notebooks/unit-05/11_query_rewrite_and_retry.ipynb` | `05-11 nb c6` (셀7) | 92 | `resolve_target_version` 3번째 복제+스키마 3+`RewrittenQuery`(~70%) | `crag_lab` import → `RewrittenQuery`+`rewriter_chain`+샘플 2회(35) | **P0** | 샤드2 C-12 |
| 33 | `notebooks/unit-05/11_query_rewrite_and_retry.ipynb` | `05-11 nb c8` (셀9) | **242** | 20필드 State+체인 4개 재선언+수동 누적(`prev=list(...)`)+라우터·빌드 | 증분 셀: [8-1] 리듀서로 State 재정의(`merge_unique_docs`·`operator.add`, 20) [8-2] `rewrite_query_node`(15) [8-3] 2차 retrieve diff(15) [8-4] 라우터+간선 추가(15) [8-5] ablation 3조건 표(20, 선택) | **P0** | 샤드2 C-12·§6-4(A) |
| 34 | `notebooks/unit-05/12_abstain_node_and_full_crag.ipynb` | `05-12 nb c4` (셀5) | 81 | 4번째 복제+`_doc_key`+스키마 4+21필드 `CRAGState`(~95%) | `crag_lab` import + `outcome` 필드 추가 diff(10) | **P0** | 샤드2 C-12 |
| 35 | `notebooks/unit-05/12_abstain_node_and_full_crag.ipynb` | `05-12 nb c6` (셀7) | **270** | **전 CRAG 재선언(~85%)**, 진짜 신규 ~30줄 | `abstain_response`(12) / 라우터 3분기 diff(10) / `generate` 출처 표기 변경(20) / `AMBIGUOUS` 이중 검색 diff(15) + 상단 "11→12 변경점 4가지" md | **P0** | 샤드2 C-12 |

#### Unit 06 — ≥60줄 15셀 (≥100줄 5셀)

| # | 노트북 파일 | 셀 | 줄 | 내용(병목) | 분해 명세 (Step-by-step) | 우선 | 근거 |
|---|---|---|---:|---|---|---|---|
| 36 | `notebooks/unit-06/01_langsmith_setup_and_first_trace.ipynb` | `06-01 nb c5` (셀6) | 75 | `MINI_GUIDE_DB`+중첩 `@traceable`+`langsmith_extra` | `MINI_GUIDE_DB`→`data/` 또는 별도 셀(25) / 자식 Span 2개(20) / Root+실행(30) | P1 | 샤드2 §6-3 #32 |
| 37 | `notebooks/unit-06/03_failure_trace_a_vs_b_diagnosis.ipynb` | `06-03 nb c3` (셀4) | 70 | 스펙 2개+`_safe_search`+인용 계약 사전 확인 | 3셀: 스펙(25) / `_safe_search`(15) / 인용 계약 확인(25) — 06-05 선행 시 축소 | P1 | 샤드2 §6-3 #34 |
| 38 | `notebooks/unit-06/03_failure_trace_a_vs_b_diagnosis.ipynb` | `06-03 nb c5` (셀6) | **230** | 3모드 검색·생성+**고장 주입 프롬프트**+정답 하드코딩 `fixed`+진단기+오케스트레이션 | [5-1] `PROMPTS` 상수(`injected_misread` 라벨, `fixed` 원칙형) [5-2] `retrieve_chunks`(30) [5-3] `generate_answer`(15) [5-4] 진단 순수함수+LLM 없는 테스트 3(50) [5-5] `run_diagnosis_case(spec)`(30, 9인자→1) | **P0** | 샤드2 C-15·§6-4(D) |
| 39 | `notebooks/unit-06/03_failure_trace_a_vs_b_diagnosis.ipynb` | `06-03 nb c11` (셀12) | **100** | fixed 실행 2건+비교표+트리 조회 | 3셀: 실행(15) / 비교표(25) / 트리 조회(`wait_for_roots`, 25) | P1 | 샤드2 §6-3 #36 |
| 40 | `notebooks/unit-06/04_golden_dataset_design.ipynb` | `06-04 nb c7` (셀8) | 75 | 멱등 upsert(`eval_utils`와 ~100% 중복) | 4셀: 페이로드(15) / 현재 vs 기대 diff 계획(순수, 25) / 적용(20) / 검증+지문(15) | P2 | 샤드2 §6-3 #37 |
| 41 | `notebooks/unit-06/05_rule_based_evaluators.ipynb` | `06-05 nb c3` (셀4) | **111** | 9줄 중첩 정규식+`match(pos)` 수동 스캐너(웹 미수록) | [3-1] 문자열 화이트리스트 개념 셀(15) [3-2] 정규식 미니 문법 3개 `(?:A|B)`·`X?`·`\s*`(15) [3-3] 엔진은 `eval_utils` import + 심화 펼침(15) | **P0** | 샤드2 C-16·§6-4(B) |
| 42 | `notebooks/unit-06/05_rule_based_evaluators.ipynb` | `06-05 nb c7` (셀8) | **140** | 4요소 인용 파서+7키 오류 dict 5회 반복+`citation_accuracy`(웹 미수록) | 규칙 표(md) 선행 → `_bad()` 헬퍼로 `parse_citations`(35) / `_parse_page_field`(30) / `citation_accuracy`(40). 웹에 접이식 수록 | **P0** | 샤드2 C-16 |
| 43 | `notebooks/unit-06/06_llm_as_judge_groundedness.ipynb` | `06-06 nb c7` (셀8) | 78 | 문맥 상수+시나리오 6종+심사관 하드 assert | 3셀: 상수(15) / 시나리오 리스트(40) / 실행·일치율 soft_check(20) | P1 | 샤드2 §6-3 #41 |
| 44 | `notebooks/unit-06/07_baseline_lcel_vs_langgraph.ipynb` | `06-07 nb c1` (셀2) | 65 | import 벽 ~30줄+데이터셋 고정 | `import langchain_lecture.eval_utils as ev`+`ev.pin_dataset("dev")`(20) | P2 | 샤드2 §6-3 #42 |
| 45 | `notebooks/unit-06/07_baseline_lcel_vs_langgraph.ipynb` | `06-07 nb c7` (셀8) | **274** | "Unit 05 CRAG"라는 이름의 **다른 그래프**(6번째 복제, 웹 미수록) | `crag_lab.build_crag_graph(vs, llm, variant="eval_v2")` import(5)+타깃 래퍼(25)+"평가용 개정판 v2 변경점 4가지" 표(md) | **P0** | 샤드2 C-17 |
| 46 | `notebooks/unit-06/08_controlled_experiment.ipynb` | `06-08 nb c9` (셀10) | 61 | `to_eval_df`+`classify_delta`+VETO | 2셀: `to_eval_df`(25) / `classify_delta`+VETO 단위 테스트(30) | P2 | 샤드2 §6-3 #44 |
| 47 | `notebooks/unit-06/09_ship_hold_decision_gate.ipynb` | `06-09 nb c1` (셀2) | 60 | import 26개 벽 | `ev` 별칭 import+`ev.pin_dataset`(15) | P2 | 샤드2 §6-3 #45 |
| 48 | `notebooks/unit-06/09_ship_hold_decision_gate.ipynb` | `06-09 nb c5` (셀6) | 63 | 후보 3종 생성기+`"2026" in q` 날짜 판별(05-09 모순)+REG01 해답 사전 내장 | 프롬프트 3종 상수(20, '도서·산간' 문구 삭제) / `build_candidate`(35, `resolve_target_version` 재사용) | **P0** | 샤드2 C-18 |
| 49 | `notebooks/unit-06/10_regression_registration_and_midterm_bridge.ipynb` | `06-10 nb c1` (셀2) | 71 | import 벽+데이터셋 3종 | `ev` 별칭+`ev.pin_dataset`×2(15) | P2 | 샤드2 §6-3 #47 |
| 50 | `notebooks/unit-06/10_regression_registration_and_midterm_bridge.ipynb` | `06-10 nb c3` (셀4) | 60 | 06-09 후보 생성기 **100% 복붙** | 공용 `gate_lab.py`에서 import → 0줄 | P1 | 샤드2 §6-3 #48 |

#### Unit 07 — ≥60줄 2셀 (≥100줄 0셀)

| # | 노트북 파일 | 셀 | 줄 | 내용(병목) | 분해 명세 (Step-by-step) | 우선 | 근거 |
|---|---|---|---:|---|---|---|---|
| 51 | `notebooks/unit-07/01_postgres_setup_and_relational_schema.ipynb` | `07-01 nb c3` (셀4) | 68 | DDL 데모+`information_schema`·`GROUP BY`·`CASE`·`JOIN` 카탈로그 조회 | 2셀: (a) DDL만 25줄 (b) "참고: 내 테이블 확인"을 `describe_schema()` 헬퍼 또는 1줄 쿼리로 | P1 | 샤드3 §4-1 |
| 52 | `notebooks/unit-07/06_async_psycopg_pool_and_session_lifecycle.ipynb` | `07-06 nb c7` (셀8) | 83 | `@asynccontextmanager`+`async with`×2+`try/yield/except/finally`(6단)+시나리오 A·B | **"뚜껑 열기" 프라이머(동기 `get_schema_conn` 해부+`yield` 순수 예제) 선행** → (a) `get_db_conn` 정의(Unit 09와 같은 시그니처) (b) 시나리오 A 롤백 (c) 시나리오 B 커밋+검증 | **P0** | 샤드3 §4-4 |

#### Unit 08 — ≥60줄 35셀 (≥100줄 5셀)

| # | 노트북 파일 | 셀 | 줄 | 내용(병목) | 분해 명세 (Step-by-step) | 우선 | 근거 |
|---|---|---|---:|---|---|---|---|
| 53 | `notebooks/unit-08/01_function_calling_and_tool_loop.ipynb` | `08-01 nb c3` (셀4) | 71 | 도서 데이터 dict 2개+도구 정의(데이터 위주) | 데이터 dict를 별도 셀로, 도구 정의 셀 ~35줄 | P2 | 샤드3 §8 #27 |
| 54 | `notebooks/unit-08/02_retriever_tool_and_db_read_tools.ipynb` | `08-02 nb c5` (셀6) | 84 | DB 도구 2+Retriever 도구+단위 점검 2 | 3셀: DB 도구 / Retriever 도구 / 단위 점검 | P1 | 샤드3 §8 #17 |
| 55 | `notebooks/unit-08/03_toolnode_and_create_agent.ipynb` | `08-03 nb c5` (셀6) | 71 | 수동 루프·ToolNode·create_agent 3방식 대조+도구 | 방식별 1셀(3)+비교 출력 셀 | P1 | 샤드3 §8 #28 |
| 56 | `notebooks/unit-08/03_toolnode_and_create_agent.ipynb` | `08-03 nb c9` (셀10) | 73 | `ModelFallback`+`ToolRetry`(인자 6)+`@wrap_tool_call(request, handler)` | **훅 지도 선행** → 3분할: (a) Fallback 단독("일부러 없는 모델명" 주석) (b) Retry 단독 (c) `@wrap_tool_call` 단독(각 ~25줄) | **P0** | 샤드3 §4-5 |
| 57 | `notebooks/unit-08/03b_agentic_workflows_5stages_with_create_agent.ipynb` | `08-03b nb c1` (셀2) | 65 | import 5종 미리(쓰기 전 import)+데이터·도구 | import를 사용 셀로 분산 → 데이터·도구만 ~40줄 | P1 | 샤드3 §4-6 |
| 58 | `notebooks/unit-08/03b_agentic_workflows_5stages_with_create_agent.ipynb` | `08-03b nb c3` (셀4) | 77 | ① Chaining: `response_format`→`structured_response`, `Field` 9개 | (a) `SpotFactSheet` 스키마 (b) 에이전트 2개 (c) 파이프라인+대조 실행 | **P0** | 샤드3 §8 #20 |
| 59 | `notebooks/unit-08/03b_agentic_workflows_5stages_with_create_agent.ipynb` | `08-03b nb c5` (셀6) | 75 | ② Routing: `@wrap_model_call`+`request.override`(fast/deep 둘 다 gpt-4o-mini) | (a) 프롬프트·모델 설정(모델 교체 자리 주석) (b) `@wrap_model_call` 라우터(~20) (c) 실행·단언 | **P0** | 샤드3 §8 #22 |
| 60 | `notebooks/unit-08/03b_agentic_workflows_5stages_with_create_agent.ipynb` | `08-03b nb c7` (셀8) | 71 | ③ Parallel: `ainvoke`+`gather`+음성 대조군 `try/raise AssertionError/except` | (a) 전문 에이전트 3 (b) `assert_rejects_empty_reports()` 헬퍼+주석 3줄 (c) 순차 vs 병렬 벤치 | **P0** | 샤드3 §8 #29 |
| 61 | `notebooks/unit-08/03b_agentic_workflows_5stages_with_create_agent.ipynb` | `08-03b nb c9` (셀10) | 68 | ④ Orchestrator: `@tool` 서브에이전트(08-11 선사용)+`TodoListMiddleware`(10B 선사용) | (a) `delegate_*` 3종 (b) 오케스트레이터(TodoList 제거/"10B 예고" 콜아웃) (c) 실행 — 옵션 A면 08-12b로 이동 | **P0** | 샤드3 §4-6 |
| 62 | `notebooks/unit-08/03b_agentic_workflows_5stages_with_create_agent.ipynb` | `08-03b nb c11` (셀12) | 85 | ⑤ Evaluator: `@after_model(can_jump_to)`+`jump_to`+역순 실행 규칙+genexpr 2개+**연출된 실패** | (a) 평가 순수 함수+단위 테스트 (b) `@after_model` 래핑+조립 (c) 실행·감사 로그; genexpr→`current_turn_messages()`·`latest_tool_json()`; 연출 공개 — 옵션 A면 08-15 "방식 2"로 이동 | **P0** | 샤드3 §4-6 |
| 63 | `notebooks/unit-08/04_skill_progressive_disclosure_basics.ipynb` | `08-04 nb c5` (셀6) | 85 | `CARE_RECORDS` 데이터+도구 3+프롬프트 조립 | 데이터 분리 → 도구 정의 셀 / 프롬프트 조립 셀 | P2 | 샤드3 §8 #15 |
| 64 | `notebooks/unit-08/05_skill_routing_and_token_budget.ipynb` | `08-05 nb c3` (셀4) | **122** | SOP 9종 dict 리터럴(데이터 위주) | `data/skills_ext/*/SKILL.md` 실제 파일로 이동(04강 파서 재사용) → ~35줄 | P1 | 샤드3 §8 #3 |
| 65 | `notebooks/unit-08/05_skill_routing_and_token_budget.ipynb` | `08-05 nb c5` (셀6) | 85 | 주문 데이터 재정의+에이전트 2종 | 04강 데이터 import → 에이전트 생성만 | P2 | 샤드3 §8 #16 |
| 66 | `notebooks/unit-08/05_skill_routing_and_token_budget.ipynb` | `08-05 nb c7` (셀8) | 75 | 벤치마크 케이스+`measure_run` | 케이스는 데이터로, `measure_run`은 모듈로 | P2 | 샤드3 §8 #23 |
| 67 | `notebooks/unit-08/06_short_term_compaction_trim_and_summary.ipynb` | `08-06 nb c11` (셀12) | 87 | `SummarizationMiddleware`+`ContextEditingMiddleware`+관측 훅+통합 단언 | 2분할: (a) Summarization("c7~c9 손구현 = 이 한 줄" 주석) (b) ContextEditing(요약 vs 치환 비용 표) | P1 | 샤드3 §4-7 |
| 68 | `notebooks/unit-08/08_runtime_context_and_3step_isolation_test.ipynb` | `08-08 nb c3` (셀4) | 88 | 시드 데이터 40줄+인증 게이트+동적 프롬프트(+미사용 import) | 시드→`data/coach_seed.json`, `RemoveMessage` import 제거 → ~40줄 | P1 | 샤드3 §4-8 |
| 69 | `notebooks/unit-08/08_runtime_context_and_3step_isolation_test.ipynb` | `08-08 nb c11` (셀12) | 84 | 5절: `@dataclass(frozen)`+시맨틱 `InMemoryStore(index=)`+`@dynamic_prompt`+`ToolRuntime[T]` | **신원 주입 판정표 선행** → (a) dataclass+`context_schema`+`@dynamic_prompt`(임베딩 없이) (b) 시맨틱 Store 검색 도구; 단언을 에이전트 응답 기준으로 정정 | **P0** | 샤드3 §4-8 |
| 70 | `notebooks/unit-08/10_mcp_client_and_tool_exposure_control.ipynb` | `08-10 nb c3` (셀4) | 90 | 24개 도구 명세+`lambda _n=name` 늦은 바인딩 | 명세→JSON, 람다→`make_dummy_tool(name, desc)` 팩토리 | P1 | 샤드3 §4-9 |
| 71 | `notebooks/unit-08/10_mcp_client_and_tool_exposure_control.ipynb` | `08-10 nb c11` (셀12) | 61 | 접두어·인터셉터 클라이언트+셀렉터 에이전트 | 2셀: 클라이언트/인터셉터 / 셀렉터 에이전트 | P2 | 샤드3 §8 #37 |
| 72 | `notebooks/unit-08/11_subagent_delegation_and_context_isolation.ipynb` | `08-11 nb c3` (셀4) | 98 | 여행 후기 카탈로그(데이터 위주) | `data/travel_reviews.json`으로 이동(08-12와 공유) | P1 | 샤드3 §8 #6 |
| 73 | `notebooks/unit-08/11_subagent_delegation_and_context_isolation.ipynb` | `08-11 nb c7` (셀8) | 73 | Pydantic 2+서브에이전트+위임 도구+측정 | 3셀: Pydantic / 서브에이전트+위임 도구("↩️ 03b ④" 역참조) / 메인 실행·측정 | P1 | 샤드3 §8 #25 |
| 74 | `notebooks/unit-08/11_subagent_delegation_and_context_isolation.ipynb` | `08-11 nb c11` (셀12) | 69 | `Command(goto, update, graph=Command.PARENT)` 핸드오프+부모·자식 그래프 | 부모·자식 다이어그램+"왜 메시지를 통째로" 박스 선행 → (a) 상태+핸드오프 도구 (b) 에이전트 2+부모 그래프 (c) 실행 | P1 | 샤드3 §4-10 |
| 75 | `notebooks/unit-08/12_single_vs_subagent_token_and_trace_audit.ipynb` | `08-12 nb c3` (셀4) | 87 | 재정의된 여행 데이터+계측 | 데이터 공유화+계측 헬퍼 모듈화(`sum_input_tokens()`) | P2 | 샤드3 §8 #13 |
| 76 | `notebooks/unit-08/12_single_vs_subagent_token_and_trace_audit.ipynb` | `08-12 nb c5` (셀6) | 63 | 벤치마크 함수+실행 | 2셀: 함수 / 실행 | P2 | 샤드3 §8 #35 |
| 77 | `notebooks/unit-08/13_read_write_separation_and_hitl_interrupt.ipynb` | `08-13 nb c3` (셀4) | 74 | 파일 도구 3+HITL 에이전트+검증 A·B | 3셀: 도구 / 에이전트+검증 A / 검증 B 해부 | P1 | 샤드3 §8 #24 |
| 78 | `notebooks/unit-08/13_read_write_separation_and_hitl_interrupt.ipynb` | `08-13 nb c7` (셀8) | **125** | reject(SQL 시뮬레이터+정규식 LIMIT 파싱)+respond(`global`) | 3분할: SQL 도구 / reject 1·2차 재개 / respond + `decide()` 헬퍼 | **P0** | 샤드3 §4-11 |
| 79 | `notebooks/unit-08/13_read_write_separation_and_hitl_interrupt.ipynb` | `08-13 nb c9` (셀10) | **119** | 다중 도구 1:1 순서 매핑+`InterruptOnConfig(when=lambda)`(6단) | 2분할: 1:1 매핑 / `when` 정책 + `decide()` 헬퍼 | **P0** | 샤드3 §4-11 |
| 80 | `notebooks/unit-08/14_indirect_prompt_injection_and_pii_guardrails.ipynb` | `08-14 nb c5` (셀6) | 76 | `PIIMiddleware` 4개+block 검증 | 리스트 컴프리헨션 압축 / block 검증 별도 셀 | P1 | 샤드3 §8 #21 |
| 81 | `notebooks/unit-08/14_indirect_prompt_injection_and_pii_guardrails.ipynb` | `08-14 nb c7` (셀8) | 69 | Read·Write 도구+전역 `SESSION_GUARD`(08-08 경고와 모순) | 도구 정의 셀 / 검증 셀 + **정상 송금 경로 셀 추가** + 경고 주석(또는 `AgentState`로 이동) | P1 | 샤드3 §4-11 |
| 82 | `notebooks/unit-08/14_indirect_prompt_injection_and_pii_guardrails.ipynb` | `08-14 nb c9` (셀10) | 95 | `@before_agent`·`@after_agent` 첫 등장+미들웨어 5개+시나리오 3 | (a) 훅 2종(훅 지도 ①⑥ 앵커) (b) 스택 조립 (c) 시나리오 A·B·C | **P0** | 샤드3 §4-11 |
| 83 | `notebooks/unit-08/15_gev_verification_and_typesafe_contracts.ipynb` | `08-15 nb c3` (셀4) | 92 | Field 제약 6종+`@model_validator`+`ValidationError.errors()` | (a) `ClubSettlementContract` (b) `verify_contract` (c) 불량·정상 대조 | P1 | 샤드3 §8 #8 |
| 84 | `notebooks/unit-08/15_gev_verification_and_typesafe_contracts.ipynb` | `08-15 nb c5` (셀6) | 62 | 회칙·스키마+평가자 프롬프트(**정답 수치 노출**) | 회칙·스키마 / 평가 함수(수치 제거) / 실행 | **P0**(누출) | 샤드3 §4-11 |
| 85 | `notebooks/unit-08/15_gev_verification_and_typesafe_contracts.ipynb` | `08-15 nb c7` (셀8) | **114** | `GEVState`+**첫 시도 하드코딩**+중첩 삼항 람다 라우팅 | (a) 상태·노드 3 (b) 이름 있는 `route_after_verifier()`로 조립 (c) 실행·출력; `force_flawed_first` 스위치 | **P0** | 샤드3 §4-11 |
| 86 | `notebooks/unit-08/16_agent_trajectory_and_state_assertion_intro.ipynb` | `08-16 nb c5` (셀6) | **188** | `run_case_a/b/c/d` 4개 **복붙**(과정 최대급 188줄) | 데이터 기반 `CASES` dict + `scripted(*steps)` + `run_case()` 1개 → ~60줄 | **P0** | 샤드3 §4-11 |
| 87 | `notebooks/unit-08/16_agent_trajectory_and_state_assertion_intro.ipynb` | `08-16 nb c7` (셀8) | 89 | `audit_trajectory_and_ledger`+성적표 루프+단언 7 | (a) 감사 함수 정의 (b) 성적표 루프+단언 | P1 | 샤드3 §8 #10 |

#### Unit 09 — ≥60줄 7셀 (≥100줄 3셀)

| # | 노트북 파일 | 셀 | 줄 | 내용(병목) | 분해 명세 (Step-by-step) | 우선 | 근거 |
|---|---|---|---:|---|---|---|---|
| 88 | `notebooks/unit-09/02_postgressaver_and_postgresstore_persistence.ipynb` | `09-02 nb c1` (셀2) | **105** | [**숨김**] 스키마 DROP/CREATE·`search_path` URI·도구 2·모델·팩토리 | HTML 승격+4셀: 스키마·URI / 도구 2종 / 팩토리 / 상수 | P1 | 샤드4 §5 #2 |
| 89 | `notebooks/unit-09/04_sse_streaming_and_hitl_resume_endpoints.ipynb` | `09-04 nb c7` (셀8) | **107** | edit 400 / 동시 2회 `[200,409]` / notice edit / reject / 원장 검증 | **SSE 생산자 12줄 브리지 선행** → 시나리오별 4셀 + 공용 `post_resume()` 헬퍼 + "3중 락 분해 실험" 셀 | **P0** | 샤드4 §3.2 |
| 90 | `notebooks/unit-09/05_session_auth_and_thread_ownership_guard.ipynb` | `09-05 nb c5` (셀6) | 73 | 401 / 403 열람 / 403 가로채기 / 200 승인 | 2셀: 거부 3종 / 정당 승인·보존 | P2 | 샤드4 §5 #5 |
| 91 | `notebooks/unit-09/07_fetch_sse_stream_reader_and_error_ui.ipynb` | `09-07 nb c7` (셀8) | 75 | `mini_sse_app` 3라우트(SSE 생산자 첫 등장)+19바이트 분절 수신 | 2셀: 서버 정의(→09-04로 일부 이동) / 수신·복원 | P1 | 샤드4 §3.4 |
| 92 | `notebooks/unit-09/08_hitl_approval_card_and_end_to_end_ui.ipynb` | `09-08 nb c5` (셀6) | **139** | [**숨김**] `CareWebConsoleDriver` (JS 콘솔의 Python 미러) | HTML 승격+메서드별 4셀+"메서드 ↔ index.html 함수" 1:1 대응표 | P1 | 샤드4 §3.4 |
| 93 | `notebooks/unit-09/08_hitl_approval_card_and_end_to_end_ui.ipynb` | `09-08 nb c7` (셀8) | 73 | 전송→F5 복원→403 유지→더블클릭 | 3셀: 전송·DB / F5·403 / 더블클릭·커밋 | P2 | 샤드4 §5 #8 |
| 94 | `notebooks/unit-09/08_hitl_approval_card_and_end_to_end_ui.ipynb` | `09-08 nb c9` (셀10) | 77 | JS 정적 계약+notice edit+409 보존+reject | 3셀: 정적 계약 / edit / 409·404·reject | P2 | 샤드4 §5 #9 |

#### Unit 10 — ≥60줄 6셀 (≥100줄 1셀)

| # | 노트북 파일 | 셀 | 줄 | 내용(병목) | 분해 명세 (Step-by-step) | 우선 | 근거 |
|---|---|---|---:|---|---|---|---|
| 95 | `notebooks/unit-10/02_dockerfile_layer_caching_and_api_image.ipynb` | `10-02 nb c9` (셀10) | 76 | `.dockerignore` fnmatch 엔진+합성 트리+용량 모델 | 삭제 권고 → `docker build` 컨텍스트 크기 비교 5줄 | P2 | 샤드4 §3.5 |
| 96 | `notebooks/unit-10/04_db_backup_restore_and_restart_drill.ipynb` | `10-04 nb c1` (셀2) | **159** | 임포트+URI+**커스텀 `BaseChatModel`**+중첩 `@tool`(FOR UPDATE·RETURNING)+시드+HITL | 가짜 모델·팩토리→`langchain_lecture.fakes`/헬퍼 → 5셀: 경로·스키마 / 시드+기처리 환불 / HITL 대기 체크포인트(헬퍼 1줄) / `checkpoints` 테이블 관찰 / 기준선 출력 | **P0** | 샤드4 §3.6 |
| 97 | `notebooks/unit-10/04_db_backup_restore_and_restart_drill.ipynb` | `10-04 nb c3` (셀4) | 82 | 8테이블 명세+재귀 지문 함수 | 2셀: 명세(데이터) / 지문 함수(30) | P1 | 샤드4 §5 #13 |
| 98 | `notebooks/unit-10/05_aws_iam_security_group_and_billing_alarm.ipynb` | `10-05 nb c7` (셀8) | 62 | Budgets JSON+감사기 | 2셀: JSON 데이터 / 감사 함수 | P2 | 샤드4 §5 #14 |
| 99 | `notebooks/unit-10/06_aws_ec2_deploy_reverse_proxy_and_runbook.ipynb` | `10-06 nb c9` (셀10) | 60 | compose config 실측+롤백 시뮬레이션+**저자 로컬 경로 하드코딩** | 2셀 + `/Users/mhso/.docker/bin/docker` → `os.environ.get("DOCKER_BIN")` 폴백 | P1 | 샤드4 §3.7 |
| 100 | `notebooks/unit-10/07_pytest_api_and_agent_smoke_suite.ipynb` | `10-07 nb c5` (셀6) | 90 | HITL 정지·끼워넣기·재시작·가로채기·edit·6중 동시(09-04/05 반복) | 3셀 + "같은 내용을 `def test_`로 쓰면" 대조 셀(pytest 3단계 다리와 연결) | P1 | 샤드4 §3.8 |

#### Unit 10B — ≥60줄 6셀 (≥100줄 3셀)

| # | 노트북 파일 | 셀 | 줄 | 내용(병목) | 분해 명세 (Step-by-step) | 우선 | 근거 |
|---|---|---|---:|---|---|---|---|
| 101 | `notebooks/unit-10b/01_deep_agents_virtual_fs_and_composite_backend.ipynb` | `10B-01 nb c3` (셀4) | 60 | 격리 폴더+120건 픽스처 생성+tiktoken | 2셀: 픽스처(→데이터 파일) / 토큰 비교 | P2 | 샤드4 §5 #17 |
| 102 | `notebooks/unit-10b/02_coding_and_analysis_harness_skills_subagents.ipynb` | `10B-02 nb c1` (셀2) | **112** | **코드 속 문자열 속 코드**(소스·테스트 삼중 따옴표)+AGENTS/SKILL 작성+초기 pytest | 소스·테스트를 `data/unit-10b/*.py` 실제 파일로 분리 → 3셀(복사 / 설정 파일 / 초기 pytest) | **P0** | 샤드4 §3.9 |
| 103 | `notebooks/unit-10b/02_coding_and_analysis_harness_skills_subagents.ipynb` | `10B-02 nb c3` (셀4) | 83 | 클린룸 평가기(`VIRTUAL_ENV=sys.prefix`)+`@tool`+SubAgent+CompiledSubAgent | 3셀: 클린룸 / SubAgent / CompiledSubAgent | P1 | 샤드4 §5 #20 |
| 104 | `notebooks/unit-10b/02_coding_and_analysis_harness_skills_subagents.ipynb` | `10B-02 nb c5` (셀6) | 60 | 코딩 하네스 실행+궤적·diff 검증 | 2셀: 실행 / 검증(soft_check) | P2 | 샤드4 §5 #21 |
| 105 | `notebooks/unit-10b/03_harness_guardrails_hitl_and_deterministic_testing.ipynb` | `10B-03 nb c1` (셀2) | **129** | 임포트+하네스+reject/edit/approve+중복 차단 | 4셀: 준비 / reject / edit / approve·중복 | **P0** | 샤드4 §3.9 |
| 106 | `notebooks/unit-10b/03_harness_guardrails_hitl_and_deterministic_testing.ipynb` | `10B-03 nb c9` (셀10) | **102** | 조건부 HITL A/B+`interrupt_after`·`update_state(as_node)`+결정 트리(무관한 4주제) | 주제별 4셀(최소 3셀) | **P0** | 샤드4 §3.9 |

#### Unit 11 — ≥60줄 22셀 (≥100줄 7셀)

| # | 노트북 파일 | 셀 | 줄 | 내용(병목) | 분해 명세 (Step-by-step) | 우선 | 근거 |
|---|---|---|---:|---|---|---|---|
| 107 | `notebooks/unit-11/01_service_end_to_end_trace_and_version_manifest.ipynb` | `11-01 nb c2` (셀3) | **100** | 재귀 마스킹+훅+`InMemoryTraceCollector`(덕타이핑)+준비 | 3셀: 재귀 마스킹 / 수집기 클래스(+"클라이언트 덕타이핑" 박스) / 스키마·색인 준비 | P1 | 샤드4 §3.10 |
| 108 | `notebooks/unit-11/01_service_end_to_end_trace_and_version_manifest.ipynb` | `11-01 nb c4` (셀5) | 63 | 5대 버전 매니페스트 생성·검증 | 2셀: 생성 / 검증 | P2 | 샤드4 §5 #25 |
| 109 | `notebooks/unit-11/01_service_end_to_end_trace_and_version_manifest.ipynb` | `11-01 nb c6` (셀7) | 93 | [**숨김**] `fetch_order_from_db`·`retrieve_policy_chunks`·`generate_care_answer` | HTML 승격, 함수별 3셀(`@traceable(run_type=…)` 하이라이트) | **P0** | 샤드4 §3.10 |
| 110 | `notebooks/unit-11/01_service_end_to_end_trace_and_version_manifest.ipynb` | `11-01 nb c8` (셀9) | **114** | 사후 마스킹 반례+정석 엔드포인트+실행 | 3셀: 반례 / 엔드포인트 정의 / 실행 | P1 | 샤드4 §3.10 |
| 111 | `notebooks/unit-11/01_service_end_to_end_trace_and_version_manifest.ipynb` | `11-01 nb c14` (셀15) | 63 | OTel 파이프라인+TracePolicy+에이전트+검증 | OTel 3단 그림 선행 → 3셀: OTel 3단 / 정책·실행(`finally` 원복 설명) / 속성 검증 | P1 | 샤드4 §3.10 |
| 112 | `notebooks/unit-11/02_production_rag_temporal_and_citation_eval.ipynb` | `11-02 nb c4` (셀5) | 83 | [**숨김**] `TEMPORAL_EVAL_CASES` 6문항+진단기 | "데이터 카드"(문항 ID·질문·기대 판본·must_include 표)로 HTML 승격, 코드는 `<details>` | **P0** | 샤드4 §3.11 |
| 113 | `notebooks/unit-11/02_production_rag_temporal_and_citation_eval.ipynb` | `11-02 nb c6` (셀7) | 69 | 3분리 진단기+합성 반례 | 2셀: 진단기 / 반례 | P2 | 샤드4 §5 #30 |
| 114 | `notebooks/unit-11/02_production_rag_temporal_and_citation_eval.ipynb` | `11-02 nb c8` (셀9) | **132** | 구조화 스키마+프롬프트 2+라우터+3모드 RAG+단언 | 5셀: 스키마·프롬프트 / 라우터 / 검색 / 생성·인용 / T02 실행 → 이후 `rag_service.answer_with_citations()`로 공용화 | P1 | 샤드4 §5 #31 |
| 115 | `notebooks/unit-11/03_agentevals_trajectory_match_modes.ipynb` | `11-03 nb c4` (셀5) | 74 | 4모드 평가기+궤적 빌더+5시나리오 행렬 | 3셀: 평가기 / 빌더 / 행렬 | P2 | 샤드4 §5 #33 |
| 116 | `notebooks/unit-11/04_approval_order_and_db_side_effect_audit.ipynb` | `11-04 nb c2` (셀3) | 86 | 2스키마 초기화+인덱스 조회+스냅샷 헬퍼 | 3셀 + **부분 고유 인덱스 DDL 원문 게재** | **P0** | 샤드4 §3.12 |
| 117 | `notebooks/unit-11/04_approval_order_and_db_side_effect_audit.ipynb` | `11-04 nb c4` (셀5) | **199** | 기준 궤적+`DeterministicAuditChatModel(BaseChatModel)`+3변형 팩토리+러너(샤드 최대) | 4셀: `REFERENCE_REFUND_TRAJ`(28) / 가짜 모델(→`fakes` 3줄) / `build_refund_audit_agent`(52, 변형 3종 표 선행) / `execute_hitl_audit_run`(50) | **P0** | 샤드4 §3.12 |
| 118 | `notebooks/unit-11/04_approval_order_and_db_side_effect_audit.ipynb` | `11-04 nb c10` (셀11) | 75 | 교차 감사기(3불변식)+4시나리오 | 2셀: 감사기 / 실행 | P1 | 샤드4 §5 #36 |
| 119 | `notebooks/unit-11/05_cost_latency_quality_pareto_comparison.ipynb` | `11-05 nb c2` (셀3) | **110** | SKILL 로더+**SOP 9종 데이터**+토큰 비교 | SOP→`data/unit-11/extra_sops.json` → ~25줄 | P1 | 샤드4 §3.11 |
| 120 | `notebooks/unit-11/05_cost_latency_quality_pareto_comparison.ipynb` | `11-05 nb c6` (셀7) | **121** | [**숨김**] 15개 도구+`load_skill`+워크로드 | 데이터 카드+도구 목록 표로 HTML 승격 | P1 | 샤드4 §3.11 |
| 121 | `notebooks/unit-11/05_cost_latency_quality_pareto_comparison.ipynb` | `11-05 nb c8` (셀9) | 83 | 통제 정책+도구 필터+변형 러너(클로저) | 3셀 | P2 | 샤드4 §5 #39 |
| 122 | `notebooks/unit-11/05_cost_latency_quality_pareto_comparison.ipynb` | `11-05 nb c12` (셀13) | 60 | 파레토 선별 게이트 | 2셀 + "실제로는 제약 하 최소비용 선택" 명시 | P2 | 샤드4 §5 #40 |
| 123 | `notebooks/unit-11/06_ci_regression_gate_and_deploy_blocker.ipynb` | `11-06 nb c8` (셀9) | 69 | CLI 래퍼+변이 파일+4회 실행 | 3셀: 래퍼 / 변이 생성("뮤테이션 테스트" 명명) / 실행·표 | P2 | 샤드4 §5 #42 |
| 124 | `notebooks/unit-11/07_canary_monitoring_and_feedback_collection.ipynb` | `11-07 nb c4` (셀5) | 61 | [**숨김**] 윈도 로그 생성기·백분위·집계 | 데이터 카드 승격 | P1 | 샤드4 §3.11 |
| 125 | `notebooks/unit-11/07_canary_monitoring_and_feedback_collection.ipynb` | `11-07 nb c8` (셀9) | 61 | 카나리 윈도 판정기 | 2셀: 롤백 규칙 / 조사 규칙 | P2 | 샤드4 §5 #45 |
| 126 | `notebooks/unit-11/08_production_incident_to_regression_loop.ipynb` | `11-08 nb c4` (셀5) | 70 | 장애 원문+헬퍼 2+취약 버전 | 3셀 | P2 | 샤드4 §5 #46 |
| 127 | `notebooks/unit-11/08_production_incident_to_regression_loop.ipynb` | `11-08 nb c6` (셀7) | 83 | 비식별화+Dev/REG/Holdout 데이터+해시 | 데이터→JSON, 코드 20줄 | P1 | 샤드4 §5 #47 |
| 128 | `notebooks/unit-11/08_production_incident_to_regression_loop.ipynb` | `11-08 nb c8` (셀9) | **103** | 수리 버전 서비스(11-02 `run_rag_variant` 거의 복제) | 11-02 공용 함수 재사용 + `- 기존 / + 수리` diff 블록만 | P1 | 샤드4 §3.13 |

### 4-C. 시점 브리지 점검 — 43일차 `Unit 12 01~04강` & 86일차 `Unit 12 05~12강`

Unit 12는 정규 시퀀스 밖의 **두 시점**에 끼워 넣은 특강 단원입니다. Part 1은 Unit 06 직후 **43일차**(중간 프로젝트 킥오프), Part 2는 Unit 11 직후 **86~87일차**(최종 프로젝트 킥오프)입니다. 수치 Δ만 보면 두 지점 모두 "휴지기"처럼 보이지만, 실제로는 **이 과정에서 선수지식 역전이 가장 체계적으로 일어나는 구간**입니다.

#### 4-C-1. 43일차 학습자의 실제 이수 범위

| 이수 완료(Unit 01~06) | **미이수**(43일차에 아직 모름) |
|---|---|
| Python 기초·Git(U01), OpenAI Responses API·Streamlit(U02), LangChain·RAG·Chroma/FAISS(U03), 워크플로 패턴·async 기초(U04), LangGraph·CRAG(U05), LangSmith·골든셋·게이트(U06) | **SQL/PostgreSQL**(U07), `create_agent`·미들웨어·MCP·HITL·`Command`(U08), **FastAPI·HTTP 상태코드(401/403/409)·SSE·JS**(U09), **Docker·pytest·CI**(U10), Deep Agents(U10B), React·TypeScript(U12-12) |

#### 4-C-2. 43일차 블라인드 스팟 (직접 확인한 증거)

| 페이지 | 문제 | 증거 |
|---|---|---|
| `web/pre-mid/unit-06/10-*.html` §4 | 중간 프로젝트 체크리스트는 있는데 **Unit 12 Part 1 링크가 0개** | `grep unit-12` = 0 (unit-06 index도 0). 브리지는 `web/pre-mid/reading-guide.html:183-190`에만 있음 |
| `web/post-mid/unit-12/index.html` | 🌱 가드와 1줄 용어집은 **좋습니다**. 다만 같은 첫 화면에 DayPilot 트리(Docker PG16 + FastAPI 5계층 + React/Vite/TS/Tailwind)와 CLI 3종 설치가 나옴 | 🌱 1개, FastAPI 6회, 409 6회, pytest 3회 |
| `12-01` | **🌱 박스 0개**(02·03·04에는 있음). 안티패턴 예시 코드가 미학습 문법 범벅 | `L133 import sqlite3`, `L139 @app.post("/replan")`, `L143 eval(call_llm(prompt))` |
| `12-02` | 자가진단 5문항 중 3문항(npm/PyPI 허용목록, `goal_id` 403 테스트, Pydantic↔TS Enum)이 Streamlit+Chroma 팀에 적용 불가 | `:253`, 409 11회 |
| `12-03` | "43일차 즉시 치환 템플릿"은 **Part 1 최고의 비계**지만 필수 검증 명령이 미학습 pytest | `:138 uv run pytest -q`, `:101 PYTHONPATH=backend/src uv run pytest ...` |
| `12-04` | EARS 5유형 예시 5행 **전부** REST/SSE/`create_agent`. EARS 문법을 보려면 `POST /api/goals/decompose`·`201`·`409`부터 해독해야 함 | pytest 11회, 409 8회, SSE 6회. `:177` 템플릿이 `tests/test_rag_abstain.py` 요구 |

#### 4-C-3. 43일차 조정 명세 (Part B 용어에 기습당하지 않게)

| # | 작업 | 대상 파일 | 내용 | 공수 |
|---|---|---|---|---|
| D43-1 | **진입 링크 카드** | `web/pre-mid/unit-06/10-*.html` §4 끝, `unit-06/index.html` | "▶ 43일차 첫날 필수: Unit 12 Part 1(00~04강) — 팀 저장소에 `AGENTS.md`와 `specs/`부터" 카드(reading-guide L183 문구 재사용) | 0.1일 |
| D43-2 | **12-01 🌱 가드** | `web/post-mid/unit-12/01-*.html` 상단 | 부록 D App A 표준 문안(몰라도 되는 것: `@app.post`(U09)·SQL(U07)·401/403/409(U09)·Docker·pytest(U10)·React·TS(U12-12) / 오늘 가져갈 것 3가지 / 검증 명령은 `smoke_rag.py`) + 12-01 전용 3줄("`@app.post`는 Unit 09 문법입니다. 오늘은 `eval`·전역 DELETE·f-string SQL 세 가지 위험만 찾으세요") | 0.1일 |
| D43-3 | **43일차 예시 탭** | `12-02`·`12-03`·`12-04` | 기존 "3대 에이전트 전역 동기화 탭" UI를 재사용해 **`[43일차 RAG 예시]` / `[86일차 DayPilot 예시]`** 탭 추가. EARS 예: *Event-driven — WHEN 사용자가 2025년 구매 주문번호로 반품 기한을 물으면, THE SYSTEM SHALL v1.0 청크만 검색해 "7일"과 `[출처: 문서명, v1.0, 1쪽]`을 반환한다.* / *Unwanted — IF 상위 3개 청크 중 질문 판본과 일치하는 청크가 0개이면, THEN THE SYSTEM SHALL 표준 보류 문장을 반환한다.* (U03·U05·U06에서 배운 판본·인용·보류 어휘만 사용) | 0.5일 |
| D43-4 | **자가진단 43일차판** | `12-02:253` | ① `.env`가 `.gitignore`에 있는가 ② 허용 패키지 목록이 `AGENTS.md`에 있는가 ③ 판본·쪽수 메타데이터가 모든 청크에 있는가 ④ 보류 문장이 표준화되어 있는가 ⑤ 기능 슬라이스마다 커밋하는가 | 0.1일 |
| D43-5 | **pytest 의존 해소** | `12-03:138`, `12-04:177` | 43일차 템플릿의 검증 명령을 `uv run python scripts/smoke_rag.py`(assert 3줄)나 U06 LangSmith 평가 실행으로 바꾸고 "pytest는 Unit 10/12에서" 각주를 답니다. 대안: 12-03에 **pytest 15분 미니 블록**(`def test_...` + `assert` 2개 + `uv run pytest -q`) | 0.2일 |
| D43-6 | **용어 노출 접기** | `unit-12/index.html` | DayPilot 트리를 `<details>`로 접고 "86일차에 다시 펼치세요" 라벨. 43일차 첫 화면에는 Part 1 목표 3가지만 | 0.1일 |
| D43-7 | **12-01 안티패턴 코드 이중화** | `12-01` L133-143 | 43일차 탭에 같은 3대 위험(`eval`·전역 삭제·문자열 조립 쿼리)을 **Streamlit + Chroma 버전**으로 보여 주는 예시 추가(`exec(llm_output)`, `collection.delete(where={})`, f-string 프롬프트 주입) | 0.2일 |

#### 4-C-4. 86일차 블라인드 스팟과 조정 명세 (React/TS를 막힘없이 읽게)

| 문제 | 증거 | 조정 |
|---|---|---|
| **진입 링크 부재** | `11-08`과 `unit-11/index.html`에 `unit-12` 링크 0개 | **D86-1** `11-08` 최종 체크리스트 아래 "▶ 86일차: Unit 12 Part 2(05~12강)" 카드. `11-08:581` "멀티스테이지 `Dockerfile`" → "`uv.lock` 잠금·비루트 `Dockerfile`"로 정정 |
| **43일 공백 후 복습 0** | `12-05`에 Part 1(01~04) 링크 0개 | **D86-2** `12-05` 서두 **"Part 1 30초 복습 카드"**: AGENTS.md 4섹션 · EARS 5유형 · 3-Strike Rollback · SSOT/Glossary를 각 1줄 + 01~04 링크 |
| **fixture 첫 등장** | `12-05:206` `@pytest.fixture(autouse=True)` + `yield`가 웹 교재 최초. U09·U10 HTML 0회 | **D86-3** 박스 "`yield` 앞 = 테스트 전 준비, 뒤 = 정리 — 09-03 `lifespan`·07-06 `get_db_conn`과 같은 모양!" + 10-07 "pytest 3단계 다리"(Wave 2 · P1-D)로 선행 해소 |
| **DI 마법** | `12-06`: `api_client` fixture가 이름으로 주입되는데 `conftest.py` 미노출, `@pytest.mark.asyncio` 무해설 | **D86-4** `conftest.py` 전문을 `<details>`로 게재(10-07에서 먼저 보여 준 그 파일) |
| **FastAPI 관용구 차이** | `12-11:227` `@app.exception_handler`×3, `CORSMiddleware`, `UserIdDep = Annotated[str, Depends(...)]`, SSE `event: token` 명명 이벤트 | **D86-5** "U09 ↔ DayPilot 관용구 대응표"(인라인 `Depends` ↔ `Annotated` 별칭, `raise HTTPException` ↔ 도메인 예외 + handler, 같은 오리진 정적 서빙 ↔ CORS, `data: {"type":...}` ↔ `event: token`) |
| **React 전제 붕괴** | `12-12:44` "Unit 09에서 `getElementById`까지 배웠더라도"인데 U09 0회, `09-09:319`와 충돌, Node 설치 안내 0 | **D86-6** "React 읽기 가이드" 패키지: ① `:44` 정정 ② 0단계 환경 박스(Node ≥20, `npm install && npm run dev`, `:5173`, 실패 증상 3가지) ③ TSX 해독 10줄 사전(현 5행 확장) ④ `BulkConfirmModal.tsx` 83줄 정독 + "버튼 문구 바꾸고 `npx tsc --noEmit`" 미션 ⑤ 부록 D App C "React 읽기 체크리스트" 학생 배포 ⑥ **UI 선택지 명시**("09강 353줄 바닐라(권장) / DayPilot React(프론트 경험자 있을 때)"), 09-09 L319와 메시지 통일 |
| **훅 스키마 3종** | `12-09` 3개 에이전트의 서로 다른 필드명(`tool_name`/`toolCall`, `permissionDecision`/`decision`, `block`/`continue`) | **D86-7** 본문은 학생이 선택한 1개 에이전트 탭 기준으로만 서술하고, 어댑터 정규화는 심화 박스로. `SECRET_FILE_RE`는 매칭/비매칭 예시 표 5행 |
| **Node 툴체인 첫 등장** | `12-07:113` `npx skills find`가 괄호 주석 하나로 등장 | **D86-8** 12-07에 "Node.js 설치 확인(`node --version`)" 각주. 12-12 사전 과제와 통합 |

> **선행 조건**: 86일차 처방의 효과는 **Unit 09 JS 랩(S7)과 Unit 10 pytest 다리(Wave 2 · P1-D)에 달려 있습니다.** 두 작업이 들어가면 12-12의 실질 Δ는 +4.0 → 약 +2.0, 12-05/06의 fixture 충격은 "복습" 수준으로 내려갑니다.

---

## 5. 병렬 실행 계획 — 완화 작업 Wave 로드맵

### 5-1. 설계 원칙

1. **파일 소유권으로 나누기**: 같은 Wave 안의 패키지는 **서로 다른 디렉터리**를 소유합니다(아래 소유권 표). 단원 경계에 걸친 작업(예: 06-10 §4의 Unit 12 링크 카드, 11-08의 86일차 카드)은 **그 파일을 소유한 패키지**에 넘겨 충돌을 막습니다.
2. **Wave 0 → 1 → 2 → 3 순서**: 공용 모듈(Wave 0)이 먼저 있어야 복붙 벽을 import로 바꿀 수 있습니다. Wave 1(P0)은 학습 차단 지점을, Wave 2(P1)는 셀 분해와 선수지식 브리지를, Wave 3(P2)은 마감 품질을 다룹니다.
3. **노트북과 HTML 동시 수정**: 셀을 나누거나 옮기면 **같은 패키지 안에서** 해당 HTML 코드 블록·셀 라벨·툴팁을 함께 고칩니다(웹 교재와 노트북의 괴리를 새로 만들지 않기).
4. **시수 불변 검증**: 각 패키지는 시수를 바꿀 때 §5-7 재배분표를 따르고, `web/index.html`·각 reading-guide·단원 index의 시수 표기를 같은 패키지에서 고칩니다.

### 5-2. 디렉터리 소유권 (Wave 1~3 공통)

| 패키지 접미사 | 소유 디렉터리·파일 |
|---|---|
| **-A** (전반부 1) | `web/pre-mid/unit-01~03/*`, `notebooks/unit-01~03/*`, `apps/unit-02/*`, `apps/unit-03/*`, `web/pre-mid/reading-guide.html` |
| **-B** (전반부 2) | `web/pre-mid/unit-04~06/*`, `notebooks/unit-04~06/*`, `apps/unit-04/*`, `apps/unit-05/*` |
| **-C** (후반부 1) | `web/post-mid/unit-07~08/*`, `notebooks/unit-07~08/*`, `apps/unit-08/*`, `data/skills*/*`, `web/post-mid/reading-guide.html` |
| **-D** (후반부 2) | `web/post-mid/unit-09·10·10b·11/*`, `notebooks/unit-09·10·10b·11/*`, `apps/unit-09/*`, `deploy/unit-10/*`, `tests/test_care_service_smoke.py`(읽기만, `conftest.py` 노출용) |
| **-E** (Unit 12) | `web/post-mid/unit-12/*`, `apps/daypilot/*`(문서·README만) |
| **W0** (공용) | `src/langchain_lecture/` **신규 파일만**(기존 `eval_utils.py`·`rag_baseline.py`·`post_mid_db.py`는 수정하지 않음), `data/eval/*`·`data/unit-*/*` 신규 JSON, `scripts/check_notebook_web_sync.py`(신규) |

### 5-3. Wave 0 — 공용 기반 (선행 · 단일 담당 · 약 2일)

| ID | 산출물 | 내용 | 사용처 |
|---|---|---|---|
| W0-1 | `src/langchain_lecture/crag_lab.py` | `resolve_target_version`, `QueryTarget`, `GradeDocument`, `EvidenceSufficiency`, `RewrittenQuery`, `_doc_key`, `merge_unique_docs`, `make_chains(llm)`, `make_init_state()`, `build_crag_graph(vs, llm, variant="u05_12"\|"eval_v2")` | 05-09~12, 06-07, 06-09/10, `apps/unit-05` |
| W0-2 | `src/langchain_lecture/workflow_lab.py` | `NoticeRequirements`(정본 이름), `step1_extract`, `extract_usage`(사용량 헬퍼 4종 통일), `contains_exact_token`(토큰 경계 3종 통일), `clamp_plan`, `EvaluationResult`·`generate_draft`·`evaluate_draft`, `with_usage` | 04-02·04·08·10·11 |
| W0-3 | `src/langchain_lecture/retrieval_metrics.py` + `data/eval/*.json` | `hit_at_k`·`recall_at_k`·`reciprocal_rank_at_k` 등 6종, 골든셋 `must_have` 문자열 + 실행 시 chunk_id 탐색 | 03-13·13b·13c·14 |
| W0-4 | `src/langchain_lecture/fakes.py` | `ScriptedChatModel(GenericFakeChatModel)`(`bind_tools`→`self`), `RuleChatModel(rules)` | 08-16, 10-04, 10B-03, 11-04, `apps/unit-09`(선택) |
| W0-5 | `src/langchain_lecture/gate_lab.py` | 06-09/10 `build_candidate`·`PROMPT_*`(원칙형, REG01 해답 제거) | 06-09, 06-10 |
| W0-6 | `src/langchain_lecture/nb_helpers.py` | `soft_check`, `load_course_app("unit-09")`, `wait_for_roots(tag, n)`(async), `fetch_trace_tree(run_id)`(sync), `decide("approve"\|"edit"\|...)`, `start_http_mcp_server(path)` 컨텍스트 매니저, `sum_input_tokens()` | 전 단원 |
| W0-7 | `data/` 이관용 JSON | 08-05 SOP 9종, 08-10 도구 24종 명세, 08-11/12 `travel_reviews.json`, 08-08 `coach_seed.json`, 11-05 `extra_sops.json`, 11-08 Dev/REG/Holdout, 13b/13c 평가셋 | D형 데이터 셀 |
| W0-8 | `scripts/check_notebook_web_sync.py` | ① ≥60줄 셀 리포트 ② **HTML이 참조하는 이름이 HTML에 정의되어 있지 않은** 숨김 셀 탐지(현재 602줄) ③ 웹 미수록 ≥55줄 셀 탐지 ④ 실 LLM 셀의 하드 `assert` 목록 | 모든 Wave의 완료 판정 |

### 5-4. Wave 1 — P0 Must-Fix Cliffs (병렬 5패키지 · 각 2~4일)

| 패키지 | 소유 | 작업 (Top 15 연결) | 예상 공수 |
|---|---|---|---|
| **P0-A** 전반부 1 | -A | ① **03-15** 동기 `list_runs` + `fetch_trace_tree` + 5셀 분할 + Trace 해부는 "06-01 미리 보기"로 표시(**S5**) ② **01-11b 브리지**에 `@classmethod`·적층·`**dict`·`perf_counter`·`getattr` 5셀 + 데코레이터 3단계 워밍업(**A7**) ③ 02-02 "API 주문서" 박스 + 인과 마스크 표 수정, 03-03 셀14 안내 ④ 실 LLM `assert` → `soft_check`(02-04·05·06, 03-12·14b·16 등 10여 곳) ⑤ 13c·14b 시수 4h 반영(목차·reading-guide·웹 헤더, §5-7) ⑥ 문서 모순 9건 정정(샤드 1 §7-6: 15강 목차, "선수지식 역전 없음", 과정 A 생략 문구, 11·14강 파일명/제목 등) | 2일 |
| **P0-B** 전반부 2 | -B | ① **06-01/02/03 `time.sleep(1.5)` → `await asyncio.sleep(1.5)`(4곳)**, 06-01 "추적 모드 ☁️/💻" 출력 1줄 + HTML 주의 박스 ② **05-11 c8·05-12 c6 증분 셀화**(`crag_lab` import, 리듀서 회수, "11→12 변경점 4가지" md)·05-10 c4·c6 분할(**S2**) ③ **06-03 c5 5셀**(고장 주입 라벨, `fixed` 원칙형) + 인용 계약 1쪽 요약 선배치, **06-05 c3 3단 노출 + c7 `_bad` 헬퍼**, 동의어 사전 holdout 누수 제거(**S8**) ④ **05-07 도구 없는 HITL 워밍업 + 거절 경로 셀 + `tools_condition` 내부 5줄**(**A1**) ⑤ **04-06 클로저 다리 + c9 3단계 분해**, 04-05 Semaphore·gather 예고 셀, 04-10 c3 점진 노출(**A4**) ⑥ 06-09 `build_candidate`가 `resolve_target_version` 재사용 + PROMPT_SHIP에서 REG01 해답 제거 → 06-10 "수리" 단계 신설 ⑦ LLM 의존 `assert` 192개 중 비결정 항목 → `soft_check`(샤드 2 §4-2 목록) ⑧ **06-10 §4에 43일차 Unit 12 Part 1 링크 카드(D43-1)** | 4일 |
| **P0-C** 후반부 1 | -C | ① **08-03b 재설계**(옵션 A 권장/B/C 택1) + c11 연출 공개 + Unit 04 브리지 표 + 역참조 링크, `unit-08/index.html` 시수 표(**S1**) ② **미들웨어 훅 지도** 신설 + 08-03 c9 3분할 + `html:456` 미션 정정 ③ **07-06 "뚜껑 열기" 프라이머 + c3·c7 3분할**(Unit 09 시그니처) + 07-05 `lock_timeout` 실험 + 07-01/07-05 부분 고유 인덱스 위반 실험(**S6**) ④ **08-16 c5 `CASES` 데이터 기반 리팩터링** + 가짜 모델 해설, 08-13 c7·c9 / 08-14 c9 / 08-15 c7 분할 + `decide()` ⑤ 08-08 신원 주입 판정표 + 5절 2분할 + 단언 정정 ⑥ 08-15 연출 공개·평가자 정답 수치 제거, 08-09 Bearer 툴팁 정정(보안 오개념) | 4일(옵션 A) / 2.5일(옵션 B·C) |
| **P0-D** 후반부 2 | -D | ① **09-06 실제 JS 랩**(`apps/unit-09/static/lab06.html`) + 09-07 앞 "JS 문법 10개 카드"(**S7** 전반) ② **09-03 FastAPI 0→1 + CODE#1 3분할**, **09-04 SSE 생산자 12줄 + 107줄 4분할 + 3중 락 분해 실험**(**A3**) ③ **10-04 가짜 모델 최소형 + `fakes` import + 159줄 5분할 + `pg_dump` 실물 경로 + `setval` 실패 우선**(**S3**) ④ **11-04 DDL 게재 + 3줄 SQL 실험 + 199줄 4분할**(**S4**) ⑤ 11-08 끝 86일차 Unit 12 Part 2 링크 카드 + L581 "멀티스테이지" 정정(D86-1) ⑥ 10-06 L293 개인 경로 하드코딩 제거 | 4일 |
| **P0-E** Unit 12 | -E | ① **12-01 🌱 가드**(D43-2) + 43일차 안티패턴 이중화(D43-7) ② **12-02/03/04 43일차 예시 탭**(D43-3) + 자가진단 43일차판(D43-4) + pytest 대체 명령(D43-5) + index DayPilot 트리 접기(D43-6) ③ **12-12 `:44` 전제 정정 + 0단계 환경 박스 + UI 선택지 명시**(**S7** 후반, D86-6 일부) | 1.5일 |

**Wave 1 완료 판정(DoD)**: Top 15 S-Tier 8건 모두 "처방 후 예상치"에 도달해야 합니다(정규화 Δ ≤ +2.0, 대상 셀 ≤ 60줄). 또 `check_notebook_web_sync.py`에서 P0 대상 셀의 하드 LLM `assert`가 0건이어야 하고, 전 노트북이 "Restart & Run All"로 끝까지 실행돼야 합니다(soft_check 경고는 허용).

### 5-5. Wave 2 — P1 셀 분해 & 선수지식 브리지 (병렬 5패키지)

| 패키지 | 소유 | 작업 | 예상 공수 |
|---|---|---|---|
| **P1-A** | -A | 01-11 2분할 + 진짜 파일 import, 01-10 상속 순서, 01-13 c3 4분할·c6 클로저 워밍업, 01-14 `run_git` 해설·터미널 대응표, 01-15 c4 3레인 다이어그램·충돌 직접 해결 4셀 / **02-06 직전 정규식 30분 미니 레슨**, 02-06 c3 3분할, 02-07 c8 3분할·파이프라인 그림, 02-08·09 분할(또는 심화 박스) + 목차 갱신, Streamlit "터미널 앱이 정본" 원칙 + `apps/unit-02` 증분 4버전 / 03-07·08·10·11 워밍업 셀, **03-13b/13c/14/14b**(`retrieval_metrics`, BM25·RRF 손계산, `DEMO_LIMIT`, ablation 표, 바이트 워밍업) + **시수 재배분(03-12·03-11 → 13c·14b·03-03/04)**, 03-16 "앱 지도" + 정합성 결정 + 증분 앱 | 5일 |
| **P1-B** | -B | 04-01 SDK↔LangChain 대응표 + 스트레스 입력, 04-02 워밍업·3분할·개명 제거, 04-04 c3·c5, 04-06 c3·c11, 04-08 `clamp_plan` 재사용·동기→비동기 diff, 04-11 `StepRecord` 통일 + 앱에 병렬 패턴 추가 / 05-03 리듀서 시점·초기 입력·병렬 필수 셀, 05-05 c5 3분할(`next_action`)·`make_init`·U04↔U05 종료조건 대응표, 05-09 진리표·`build_chroma_filter` 독립, 05-13 앱 `thread_id` 멀티턴 옵션 / 06-01 노출 순서 재배치·`wait_for_roots`, 06-02 DSL 헬퍼·기록 채널 선택표, **06-07 `crag_lab` variant + "평가용 개정판 v2" 변경점 표 + `ExperimentResults` 미니 셀**, **06-09 `mini_gate` 직접 구현**, 06-10 import 벽 해소, **웹 미수록 ≥55줄 셀 13개 접이식 수록** | 5일 |
| **P1-C** | -C | `post-mid/reading-guide.html:54` "후반부 파이썬 문법 브리지 6종" + `notebooks/unit-07/00_python_bridge.ipynb` 신설, 07-01 🔮 표시·c3 2분할, 07-03 Fan-out 나쁜 예·실습 문구 정정·HTML `Cell 6` 복원, 07-05 c9 2분할 / 08-02 c5, 08-03 c5, 08-06 c11 2분할, 08-11 부모·자식 다이어그램·"왜 메시지를 통째로" 박스·c7·c11 분할, 08-14 `SESSION_GUARD` 경고·정상 송금 경로, 08-15 c3, 08-16 c1·c7, **D형 데이터 셀 7개 `data/` 이관**(08-05 c3, 08-10 c3, 08-11 c3, 08-08 c3 등), 역참조 링크 일괄(11→03b ④, 14→03b ⑤, 15→03b ⑤·U04-09) | 4일 |
| **P1-D** | -D | **10-07 "pytest 3단계 다리" + `conftest.py` 전문 게재 + 학생 미션을 "테스트 1개 직접 작성"으로**, **숨김 셀 6개 HTML 승격**(09-02 c1, 09-08 c5 + 메서드↔JS 대응표, 11-01 c6, 11-02 c4 데이터 카드, 11-05 c6, 11-07 c4), **11-01 덕타이핑 박스 + OTel 3단 그림 + c2/c8/c14 분할**, `care_agent_api.py` 읽기 지도 + `care_agent_api_lite.py`, 09-07 바이트 디코딩 분리·09-08 실제 브라우저 실습 2절로·`Object.freeze` 버그 재현, 09-05 c5, 10-04 c3, 11-04 c2·c10, 11-05 c2(SOP → JSON), 11-08 c6 | 5일 |
| **P1-E** | -E | **12-12 React 읽기 가이드 완성**(TSX 10줄 사전, `BulkConfirmModal.tsx` 정독, 부록 D App C 체크리스트 배포), **12-05 Part 1 30초 복습 카드 + fixture=lifespan 박스**(D86-2·3), 12-06 `conftest.py` 노출(D86-4), **12-11 U09↔DayPilot 관용구 대응표 + `{{}}` 그림**(D86-5) | 2일 |

**Wave 2 완료 판정**: `check_notebook_web_sync.py` 기준으로 숨김 셀 0, 웹 미수록 ≥55줄 셀 0, P0/P1 표시된 ≥60줄 셀 전부 분해(§4-B), §4-A 프라이머 배치표의 P1 행이 모두 삽입되어 있어야 합니다.

### 5-6. Wave 3 — P2 Polish (병렬 5패키지)

| 패키지 | 작업 |
|---|---|
| **P2-A** | Streamlit 웹 출력 블록의 ANSI 코드·경고·로컬 경로 정리(`10-streamlit-basics-text-display.html:86-130`), FreshMarket 도메인 카드 고정(03-05), 공용 모듈 "소스 보기" 셀(`inspect.getsource`), 셀 번호 표기 혼용 정리, `use_container_width` → `width="stretch"`, `unit-01/index.html` 09~15강 이동 카드, 02-02 마크다운 섹션 번호 |
| **P2-B** | 04-01 c11·04-09 c5·04-11 c3·05-04·06-04 c7·06-08 c9 등 P2 셀 분할, 06-09 게이트 민감도 미니 실험(선택), 06-08 p95 계산 추가 또는 삭제, MRR@K 절단 주의 문구, 고급 pandas 주석 |
| **P2-C** | 셀 라벨 체계 통일(Unit 07 `Cell N` → `In [N]`), "수동 while 루프" → "상한 있는 반복 루프", 08-16 `html:416` "유일한 PASS" 문구, 08-04 `html:325` 서술과 단언 일치, 중복 구현 통합(인젝션 정화기·SKILL 파서·`usage_metadata` 합산), 03b 도메인을 직전 강의(도서관)와 통일 검토, SKILL.md 유령 도구(`execute_refund_ticket`·`create_refund_ticket`) 표기, 08-06 `"__end__"`/`END` 주석 |
| **P2-D** | **Unit 10 "실행 우선, 시뮬레이션은 심화"**: 10-02/03/08 1절에 Dockerfile 26줄·compose 41줄·workflow 59줄 **원문 정독 + 줄별 주석**, 실제 `docker build` 2회(`CACHED` 관찰, 스킵 가드), 10-02 `.dockerignore` 엔진 삭제, 10-08 Actions 스크린샷 / 10-06 "EC2 0→배포 12단계" / 10B-02 소스·테스트를 실제 파일로, **10B-03 3h + L393 4분할**(10B-01 −1h) / 11-02·11-08 `rag_service` 공용화 + diff 블록 / 09-00 L203 Docker 각주 / 11-05 "파레토 = 제약 하 최소비용" 명시 / 11-06 "뮤테이션 테스트" 명명 |
| **P2-E** | 12-09 단일 에이전트 기준 서술 + 정규식 매칭 표(D86-7), 12-07 Node 설치 각주(D86-8), 12-08 설정 포맷 3종 정리 |

### 5-7. 시수 재배분 총괄표 (모두 합계 0 · `600h`/`960h` 불변)

| 단원 | 빼는 곳 | 더하는 곳 | 합계 | 근거 |
|---|---|---|---|---|
| Unit 03 | 03-12 12→8h (−4), 03-11 8→6h (−2) | 03-13c 2→4h (+2), 03-14b 2→4h (+2), 03-03/04를 15일차로 분리 (+2) | **0** | 샤드 1 §7-4 |
| Unit 04 | — | 04-05/04-06 일차 교환(하룻밤 간격) | **0** | 샤드 2 C-03 |
| Unit 05 | (선택) 05-06·05-08 휴지기 강의 | 05-07 a/b 2분할 | **0** (실제 배정 시수 확인 후) | 샤드 2 C-09 |
| Unit 07 | 07-02 −0.5h, 07-04 −0.5h | 07-06 4→5h (+1) | **0** | 샤드 3 §4-4 |
| Unit 08 (옵션 A) | 08-04 −1.5, 08-05 −1.5, 08-10 −1, 08-12 −1, 08-13 −1 | 08-12b 신설 +3, 08-14 +1, 08-15 +2 | **0** (104h 유지) | 샤드 3 §9 |
| Unit 08 (옵션 B) | 08-04 −2, 08-05 −2 | 08-03b 4→8h (+4) | **0** | 샤드 3 §4-6 |
| Unit 09 | 09-06 5h 안에서 | 2h를 실제 JS 랩으로 | **0** | 샤드 4 §6.6 |
| Unit 10 | 10-07 8h 안에서 | 2h를 pytest 작성 랩으로 | **0** | 샤드 4 §6.6 |
| Unit 10B | 10B-01 −1h | 10B-03 2→3h (+1) | **0** (8h 유지) | 샤드 4 §6.6 |
| Unit 12 | — | 12-12 2h + 사전 과제(Node 설치·`npm run dev`) | **0** | 샤드 4 §6.6 |
| Unit 01 | 01-11 4h 안에서 | 11a/11b 2+2h, `importlib` 제거로 생긴 시간을 브리지에 | **0** | 샤드 1 C1 |

### 5-8. 처방 적용 후 기대 곡선

| 지표 | 현재 | Wave 1 후(예상) | Wave 3 후(예상) |
|---|---:|---:|---:|
| Severe Cliff(정규화 Δ ≥ +2.0) | 13 | ≤ 5 | ≤ 2 |
| Moderate Spike | 19 | ≤ 14 | ≤ 8 |
| 체감 8.5 이상 강의 | 13 (03-15, 05-11, 05-12, 06-05, 07-06, 08-03b, 09-04, 10-04, 10B-02, 10B-03, 11-01, 11-04, 12-12) | ≤ 5 | ≤ 2 |
| ≥60줄 셀 | 128 | ~85 | ≤ 20(데이터·심화 펼침 한정) |
| ≥100줄 셀 | 34 | ~12 | 0 |
| 숨김 셀(HTML 미노출 정의) | 6셀 · 602줄 | 6 | 0 |
| 웹 미수록 ≥55줄 셀 | 13 | 13 | 0 |
| 최대 정규화 Δ | +4.0 (10-04) | ≤ +2.0 | ≤ +1.5 |

> 샤드 2 §7-2의 Unit 04~06 처방 후 예상 곡선(최대 Δ +1.2 이내), 샤드 4 §7의 Δ 완화 수치, 샤드 3 §4-6 옵션 C의 9.5 → 7.0 추정을 합친 값입니다. 각 패키지는 완료할 때 해당 강의를 다시 채점해 이 표를 갱신하세요.

---

## 부록 — 샤드 원문 보존 (Zero-Detail-Loss)

> 4개 샤드 보고서에서 §3 "절벽 해부"로 옮긴 부분과 §3 통합 표에 모든 열을 옮긴 "강의별 난이도 표"를 뺀 **나머지 전부**를 원문 그대로 실었습니다(제목 수준만 2단계 내림). 이 부록과 §3을 합치면 4개 샤드의 모든 내용이 보존됩니다. 샤드 임시 파일은 이 종합본을 만든 뒤 삭제했습니다.


## 부록 A. OPUS-SHARD-1 원문 (Unit 01~03) — 요약·곡선·선수지식·거대 셀·구조 이슈·로드맵·원자료

### OPUS-SHARD-1 · Unit 01 ~ Unit 03 난이도 절벽(Difficulty Cliff) 정밀 감사 보고서

> **감사 대상(Part A1)**: `web/index.html`, `web/pre-mid/reading-guide.html`, `web/pre-mid/unit-01~03/*.html`(50쪽: 단원 도입 3 + 강의 47), `notebooks/unit-01~03/*.ipynb`(47개), `apps/unit-02/*.py`(4개), `apps/unit-03/01_rag_chatbot.py`, `src/langchain_lecture/rag_baseline.py`
> **감사 방식**: 노트북 47개 전 셀(코드·마크다운)과 웹 교재 50쪽 본문 전량 정독(표본 추출 없음). 정량 지표는 스크립트로 전수 측정(셀별 줄 수, `<pre>` 블록 줄 수). 앱·공용 모듈은 구조 및 레슨 정합성 위주로 확인.
> **읽기 전용 원칙 준수**: 강의 파일은 한 글자도 수정하지 않았습니다. 본 파일만 신규 작성했습니다.
> **작성일**: 2026-11-29

---

#### 0. 읽기 전에 — 표기 규약과 평가 기준

| 항목 | 규약 |
|---|---|
| **셀 번호** | 웹 교재가 쓰는 `(셀 N)` 표기와 동일한 **1-기반, 마크다운 셀 포함** 번호입니다. 예: `13b · 셀10` = 노트북 11번째 셀이 아니라 **10번째 셀**(0-기반 인덱스 9). |
| **줄 번호** | 노트북은 `.ipynb` JSON 파일 안에서 해당 셀 `source`가 차지하는 **파일 줄 범위**(`L366-446`)입니다. 웹 교재는 `.html` 파일의 실제 줄 번호입니다. |
| **체감 난이도** | 비전공 입문자(과정 A, 파이썬 첫 경험) 기준 1.0~10.0. 코드 길이·신규 개념 수·수식/알고리즘 비약·추상화 계층 수·선행 지식 역전·배정 시간 대비 분량을 종합 평가했습니다. |
| **Δ (점프폭)** | 직전 강의 대비 체감 난이도 차이. **Δ ≥ +1.5**를 "절벽", Δ가 작아도 신규 개념 ≥ 14개 또는 선행 지식 역전이 있으면 "인지 과부하 절벽"으로 분류했습니다. |
| **신규 개념 수** | 해당 강의에서 처음 등장(또는 처음 실사용)하는 문법·API·CS 용어 수의 감사자 집계치입니다. |
| **최대 셀 / 총 코드** | 노트북 코드 셀 최대 줄 수 / 노트북 전체 코드 줄 수. 단원 도입(index) 페이지는 웹 `<pre>` 기준. |

---

#### 1. 핵심 요약 (Executive Summary)

##### 1-1. 한 문단 결론

Unit 01 과정 A(01~08강)는 **이 과정에서 가장 잘 설계된 구간**입니다. 한 강에 하나의 멘탈 모델, 8셀 이하 짧은 코드, `❌ 재현 → ✅ 해결` 대조, 마지막 실험 셀이라는 리듬이 일정하고 Δ도 +0.5씩 완만합니다. 문제는 그 뒤입니다. **(1) 01-09~01-11에서 개념 수가 급증**(01-11 한 강에 신규 개념 20개)하고, **(2) "과정 A는 12~13강을 건너뛰어도 지장 없다"는 약속이 깨집니다**(`@classmethod`·데코레이터 적층·`**` 언패킹·`time.perf_counter`가 Unit 02~03에서 설명 없이 등장). **(3) Unit 02 후반(06~09강)은 제목보다 범위가 훨씬 넓고**, **(4) Unit 03은 13b~15강에서 8.0~8.5의 고원(plateau)을 이루는데 그중 가장 무거운 13c·14b에 각 2시간만 배정**되어 있습니다. 결정적으로 **03-15는 Unit 04-05에서야 배우는 `async/await`를 최상위 `await`로 그대로 사용**하고 있어, reading-guide가 공언한 "선수지식 역전 없는 단계별 심화"와 정면으로 충돌합니다.

##### 1-2. 10대 절벽 (우선순위순)

| 순위 | 위치 | 절벽 유형 | 한 줄 진단 |
|---|---|---|---|
| 1 | **03-15 · 셀10** (`L357-440`, 84줄) | 선수지식 역전 + 거대 셀 | `page = await ls_client.runs.query(...)`(`L416`) — async는 Unit 04-05 주제. LangSmith(Unit 06)도 선사용. 단원 목차는 "동기 `Client.list_runs()`"라고 기술(`unit-03/index.html:227`) |
| 2 | **03-13b · 셀4/셀8/셀10** | 수식·알고리즘 비약 | BM25 IDF·TF 포화식 + 알터네이션/한글 범위 정규식 토크나이저 + RRF를 한 강에. Δ **+1.5** |
| 3 | **03-13c · 셀2/셀12** (69줄·89줄) | 거대 셀 + 시간 부족 | 청크마다 LLM 호출, LangChain↔OpenAI SDK 혼용. **배정 2시간** |
| 4 | **03-14b · 셀6/셀8** (80줄·84줄) | 거대 셀 + 시간 부족 | 바이트→base64→Data URI→중첩 Pydantic→멀티모달 입력 배열. **배정 2시간** |
| 5 | **01-11 전체** (신규 개념 20개) | 인지 과부하 | 모듈·dotenv·TypedDict·dataclass + 5종 브리지를 한 강에. 웹에 없는 `importlib` 동적 임포트(`셀6`). 파일명은 `async_intro`인데 async 내용 0줄 |
| 6 | **02-06 · 셀4** (63줄) | 미설명 문법 압축 | 정규식 컴파일·캡처 그룹·비탐욕·앵커 + 실 LLM 출력에 `assert ok`. Δ **+1.5** |
| 7 | **03-07 · 셀10** (62줄) | 추론 비약 + 거대 셀 | 구분자 우선순위 × `page_joiner` 상호작용을 격자 실험으로 추론. Δ **+2.0** |
| 8 | **03-10 · 셀6/셀8** | 추상화 계층 점프 | `chromadb` 네이티브 클라이언트 + LangChain 래퍼 + 블랙박스 `NativeFAISSStore`. Δ **+1.5** |
| 9 | **02-08 · 02-09** | 범위 폭주 | 08강 제목은 "이력·정정"이지만 실제로는 `previous_response_id`·스트리밍 이벤트·`web_search` 출처 파싱까지. 09강은 pandas·추론 모델·캐시·`store=False`·ZDR까지 |
| 10 | **01-14 / 01-15** | 이중 추상화 | Git 첫 경험을 터미널이 아닌 `subprocess.run` 파이썬 래퍼로. 15강은 50·49·40줄 셀 3개, 충돌을 "손으로 해결"하는 장면이 없음 |

##### 1-3. 코디네이터 사전 가설 검증 결과

| 가설 | 판정 | 실제 근거 |
|---|---|---|
| `01-10 → 01-11` 타입·async·동적 임포트 | **부분 확인** | 동적 임포트(`11 · 셀6`, `L141-171`)와 타입 힌트는 확인. **async는 01-11에 전혀 없음**(파일명 불일치). async 공백이 03-15로 전이됨 |
| `01-11 → 01-12/13` 과정 B 전환 | **확인** | 12강 `셀12` 53줄, 13강 `셀4` 68줄, 클로저·`nonlocal`·데코레이터 적층. **추가로 "건너뛰어도 지장 없음" 약속 위반 확인**(§3 C2) |
| `01-14/15` subprocess Git 시뮬레이션 | **확인** | `run_git`(`14 · L54`), `make_mini_ipynb`(`15 · L67`), `nbconvert` 서브프로세스 |
| `02-02` 비전공자용 Q/K/V 행렬 수학 | **기각(반박)** | 행렬 수학은 **없음**. Q/K/V는 비유만(`02-transformer-and-attention.html:43-50`), 코드는 softmax 4줄. 진짜 문제는 **03강보다 먼저 `client.responses.create` 사용**(`02 · 셀6`)과 **인과 마스크 표(균등 25%)가 셀4 softmax 예시와 불일치**한다는 점 |
| `02-07` Pydantic | **부분 확인** | 7줄 첫 성공 설계는 우수. 셀8의 `@field_validator`+`@classmethod` 적층·`mode`·문자열 전방 참조가 국소 절벽 |
| `03-03` LCEL `\|` 파이프 & `RunnablePassthrough.assign` | **부분 기각** | `\|`는 3단계 수동 분해 후 결합으로 **잘 설계됨**. `.assign`은 03-03이 아니라 **03-11 · 셀12**에 있음. 03-03의 진짜 문제는 셀14의 **dict→`RunnableParallel` 자동 변환을 04강 설명보다 먼저 사용** |
| `03-05` 정규식 표 정규화 | **대체로 기각** | lookahead 1개(`(?=\S)`)와 단순 `startswith` 매칭뿐인 경미한 수준. 진짜 정규식 절벽은 **03-12 · 셀8**과 **03-13b · 셀4** |
| `03-10` 커스텀 `NativeFAISSStore` | **확인** | 소스가 `rag_baseline.py:227`에 숨겨진 블랙박스. 네이티브 `chromadb` 경로까지 겹침 |
| `03-13b` 자작 BM25 수식 + RRF | **확인** | 상위 3대 절벽 |
| `03-14b` base64 Vision PDF | **확인** | 80/84줄 셀. 개념 자체보다 **2시간 배정**이 더 큰 문제 |
| `03-16` `AppTest` | **부분 기각** | `AppTest`는 02-10~13에서 이미 4번 사용. 진짜 절벽은 **507줄 앱**과 앱에서 처음 나오는 개념(`contextualize_query`, `@traceable`, `st.empty`), 그리고 13b~14b에서 배운 기법을 앱이 쓰지 않는다는 불일치 |

---

#### 2. 난이도 곡선 개관

```
난이도 10 ┤
        9 ┤                                                                              ▇
        8 ┤                                                                      ▇ ▇ ▇   ▇
        7 ┤                       ▇ ▇                       ▇                  ▇       ▇   ▇
        6 ┤                     ▇       ▇           ▇ ▇   ▇ ▇         ▇ ▇ ▇ ▇ ▇ ▇ ▇
        5 ┤               ▇ ▇ ▇       ▇         ▇ ▇ ▇           ▇ ▇ ▇ ▇           
        4 ┤           ▇ ▇               ▇   ▇ ▇           ▇ ▇           ▇
        3 ┤     ▇ ▇ ▇           ▇   ▇ ▇                         
        2 ┤   ▇                                                       
        1 ┤ ▇                                                          
          └─────────────────────────────────────────────────────────────────────────────────
           U01: 01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 | U02: 01..13 | U03: 01..16(+b,c)
```

| 구간 | 평균 난이도 | 형태 | 진단 |
|---|---|---|---|
| U01 01~08 | 2.9 | 완만한 직선(Δ ≤ +0.5) | 모범 구간. 그대로 유지 |
| U01 09~11 | 5.7 | 가파른 계단(+1.0, +0.5, +1.0) | 4~5일차에 예외·파일·클래스·모듈·타입·브리지가 한꺼번에 |
| U01 12~13(B) | 7.25 | 고원 | 경험자용으로는 적정. 다만 Track A가 놓치는 문법이 Unit 02~03에서 재등장 |
| U01 14~15 | 6.0 | 도메인 전환 + 이중 추상화 | Git 개념과 subprocess 파이썬을 동시에 학습 |
| U02 01~05 | 3.7 | 리셋 후 완만 | 양호(02-02 API 선사용만 수정 필요) |
| U02 06~09 | 6.1 | 계단식 상승(+1.5 → 0 → +1.0 → +0.5) | 범위 폭주 구간 |
| U02 10~13 | 5.1 | 리셋 후 +2.5 | 노트북 ↔ 앱 패러다임 혼선, 13강에서 앱이 252줄로 급증 |
| U03 01~04 | 5.25 | 하루(14일차 8h)에 +2.0 | 일일 밀도 절벽 |
| U03 05~12 | 5.9 | 톱니형(07·10에 Δ≥+1.5) | 07·08·10이 국소 절벽 |
| U03 13~16 | 7.8 | **8.0~8.5 고원** | 가장 무거운 구간인데 13c·14b 배정 시간이 가장 짧음 |

---


> *(샤드 1 §3 강의별 난이도 표 → 본문 §3-1~§3-3 통합 표로, §4 절벽 상세 C1~C22 → 본문 §3-1~§3-3 "절벽 해부"로 이관)*

#### 5. 미설명 선수지식 인벤토리 (Unexplained Prerequisites Inventory)

> "최초 사용"은 실제 코드에 처음 등장한 위치이고, "정식 설명"은 웹 또는 노트북 마크다운이 그 개념을 처음 설명하는 위치입니다. **역전**은 설명보다 사용이 먼저인 경우입니다.

##### 5-1. 파이썬 문법

| # | 항목 | 최초 사용 | 정식 설명 | 갭 | 심각도 | 처방 |
|---|---|---|---|---|---|---|
| 1 | `import` / `from … import` | 01-01 · 셀2 | 01-11 | 10강 역전 | 낮음 | 01-01 셀2에 "지금은 '강의 도구 상자를 연다'로만 이해" 주석 |
| 2 | f-string, `.__name__` | 01-01 · 셀8 | 01-02 / 미설명 | 1강 역전(예고 주석 있음) | 낮음 | 현행 유지 |
| 3 | `assert` | 01-01 · 셀4 | 01-01 웹(`:71`) | 노트북엔 설명 없음 | 낮음 | 노트북 셀3 마크다운에 1줄 |
| 4 | `hash()`, `isinstance()` | 01-03 · 셀14 | `isinstance` 미설명 | 영구 미설명 | 중 | 03강 용어 돋보기에 1줄 |
| 5 | `enumerate(…, start=1)` + 중첩 튜플 언패킹 `for i, (a, b) in` | 01-03 · 셀16 | 01-07 | 4강 역전 | 중 | 03강 실험 셀은 `for role, content in` 단순형으로 |
| 6 | 타입 힌트 `x: int`, `-> int`, `list[dict] \| None` | 01-08 · 셀4 | 01-11 | 3강 역전 | 중 | 08강 첫 셀 위에 "`: int`는 설명용 이름표, 실행에는 영향 없음" 박스 |
| 7 | 함수 객체를 값으로 다루기(고차 함수) | 01-09 · 셀4 | 주석 1줄 | 데코레이터 기반 개념인데 미정리 | 중 | C1 워밍업 ①로 개념화 |
| 8 | `!r` 변환 플래그 | 01-09 · 셀6 | 미설명 | Unit 01~03 노트북에서 총 10회 사용 | 중 | 09강에 "`{x!r}` = `repr(x)`" 1줄 |
| 9 | 상속 `class A(B)`, `super()` | 01-10 · 셀12 | 01-11 브리지 | 1강 역전 | 중 | C1-④ |
| 10 | `x or 기본값` 관용구 | 01-10 · 셀8 | 미설명 | 02-07·03 앱에서도 사용 | 중 | 06강 Truthy 절에 응용 예시 |
| 11 | `importlib.util` 동적 임포트 | 01-11 · 셀6 | **웹 미수록** | 영구 미설명 | 높음 | C1-② |
| 12 | 클로저·중첩 함수·`*args, **kwargs` 전달 | 01-11 · 셀14 | 01-13(과정 B) | 과정 A 미설명 | 높음 | C1-③ |
| 13 | `@classmethod` | 01-12(B) / **과정 A는 02-07 · 셀8** | 02-07 웹 툴팁 | 과정 A 공백 | 높음 | C2-1 |
| 14 | 데코레이터 적층 | 01-13(B) / **과정 A는 02-07 · 셀8** | 없음 | 과정 A 공백 | 높음 | C2-1, C6 |
| 15 | `**dict` 언패킹 리터럴 | 01-13(B) / **과정 A는 02-09 · 셀4** | 없음 | 과정 A 공백 | 중 | C2-1, C8-3 |
| 16 | `time.perf_counter()` | 01-13(B) / **과정 A는 02-08 · 셀14** | 없음 | 과정 A 공백 | 낮음 | C2-1 |
| 17 | `subprocess.run`, `sys.executable` | 01-14 · 셀2 | 없음 | 영구 미설명 | 중 | C3-2 |
| 18 | `TemporaryDirectory()` 객체 방식(`.name`, `.cleanup()`) | 01-14 · 셀2 | 09강은 `with` 방식만 | 형태 차이 미설명 | 낮음 | 14강 주석 |
| 19 | `getattr(obj, name, default)` | 02-05 · 셀4 | 02-08 웹(`:352`) | 3강 역전 | 중 | 05강에 1줄 |
| 20 | `any()/all()` + 제너레이터 식 | 01-13(B) · 셀4 / 과정 A는 01-15 · 셀6 → 02-04 · 셀4·6·8 | 없음 | 영구 미설명 | 중 | 07강 컴프리헨션 절에 "대괄호 대신 괄호 = 하나씩 계산" 박스 |
| 21 | `next(gen, default)` | 03-13 · 셀8 | 없음 | 영구 미설명 | 중 | 13강 셀8 주석 |
| 22 | 정규식 계단(앵커·그룹·비탐욕·lookaround·비캡처·알터네이션·한글 범위) | 01-11 → 01-12(B) → 02-06 → 03-05 → 03-07 → 03-12 → 03-13b | 01-11 브리지(search/sub 2줄)뿐 | **체계적 설명 부재** | 높음 | §7-1 "정규식 미니 레슨" 신설 |
| 23 | `collections.Counter` | 03-13b · 셀4 | 없음 | 영구 미설명 | 중 | C17-1 |
| 24 | `math.exp`, `math.log` | 02-02 · 셀4 / 03-13b | 부분(02-02 웹) | log 미설명 | 중 | C17-1 |
| 25 | `logging.Logger.manager.loggerDict`, `*` 리스트 언패킹 | 02-10 · 셀2 | 없음 | 매 강 반복 | 낮음 | C9-2 |
| 26 | `from __future__ import annotations` | apps/unit-02/*.py `L14·16` | 없음 | 영구 미설명 | 낮음 | 앱 상단 주석 1줄 |
| 27 | 문자열 전방 참조 반환 타입 `-> "MeetingSchedule"` | 02-07 · 셀8 | 없음 | 영구 미설명 | 낮음 | C6-3 |
| 28 | **`async` / `await`** | **03-15 · 셀10** | **Unit 04-05** | **치명적 역전** | **최고** | C21 |
| 29 | `types.SimpleNamespace`, `uuid.uuid4()`, `warnings` | 03-15 · 셀2/8/10 | 없음 | 영구 미설명 | 중 | 15강 주석 |
| 30 | `{**m, "k": v}` 병합 | 03-13c · 셀6 | 없음 | 과정 A 공백 | 중 | #15와 통합 처방 |

##### 5-2. 라이브러리 · API

| # | 항목 | 최초 사용 | 정식 설명 | 갭 | 심각도 | 처방 |
|---|---|---|---|---|---|---|
| 31 | `client.responses.create(instructions, temperature, max_output_tokens)` | **02-02 · 셀6** | 02-03 | 1강 역전 | 높음 | C4-1 |
| 32 | pandas `DataFrame` | 02-09 · 셀4 | 02-09 웹 1문장(`:146`) | 노트북 미설명 | 중 | C8-2 |
| 33 | numpy(`@`, `axis`, `argsort`) | 03-08 · 셀6 | 03-08 웹(`:98-103`) | 노트북에서 해설보다 먼저 사용 | 중 | C13-3 |
| 34 | `AppTest` | 02-10 · 셀8 | 02-10 웹 1문장(`:248`) | "헤드리스 테스트" 개념 얕음 | 낮음 | 10강에 "로봇이 대신 클릭해 보는 검사" 비유 |
| 35 | `@st.cache_data` | 03-15 · 셀6 / 03-16 | 03-15 표(`:47-50`) | Unit 02엔 `cache_resource`만 | 중 | 02-13에 두 캐시 비교 박스 미리 |
| 36 | dict → `RunnableParallel` 자동 변환 | **03-03 · 셀14** | 03-04 · 셀12 | 1강 역전 | 중 | C10-2 |
| 37 | `chromadb` 네이티브 클라이언트 | 03-10 · 셀6 | 없음 | 영구 미설명 | 중 | C14-3 |
| 38 | `NativeFAISSStore`, `split_manual_pages`, `format_docs_with_citations` 내부 | 03-05~ | 블랙박스 | 소스 미공개 | 중 | §7-5 |
| 39 | `SimpleBM25Retriever.search(..., allowed_ids=)` | 03-13c / 03-14 | 13b는 다른 API | 조용한 API 변경 | 중 | C17-5 |
| 40 | LangSmith(`tracing_context`, `wait_for_all_tracers`, `runs.query`, Run 트리) | 03-15 · 셀10 | Unit 06 | 역전 | 높음 | C21-4 |
| 41 | `@traceable` | 03-16 앱 | Unit 06-01 | 역전 | 중 | C22-1 |
| 42 | 질의 재작성(Standalone Query) | 03-16 앱 `L218` | Unit 05-11 | 역전 | 중 | C22-2 |
| 43 | `PIL.Image`, `io.BytesIO`, `base64` | 03-14b · 셀4/6 | 03-14b 웹(`:31`) base64만 | `BytesIO` 미설명 | 중 | C20-1 |
| 44 | `ChatOpenAI(use_responses_api=True)`, `.text` | 03-01 · 셀16 | 03-01 웹 박스(`:249-252`) | 왜 필요한지 약함 | 낮음 | "선택 심화" 표시 |

##### 5-3. CS · 도메인 용어

| # | 용어 | 최초 사용 | 설명 여부 | 처방 |
|---|---|---|---|---|
| 45 | 스레드 풀 / 동시 요청 | 03-04 · 셀6 | 미설명 | "주문 4건을 직원 4명이 동시에 받음" 비유 1줄 |
| 46 | 이터레이터·제너레이터 | 01-09(`for line in f`) / 03-04 웹(`:37-39`) | 03-04에서 처음 설명 | 07강 반복문에 미리 1줄 |
| 47 | KV 캐시 | 02-09 · 셀15 마크다운 | 미설명 | 삭제하거나 "앞부분 계산 결과 재사용" 풀이 |
| 48 | 연산자 오버로딩(`__or__`) | 03-03 웹(`:31-32`) | 설명 있음(양호) | 현행 유지 |
| 49 | HNSW / ANN / Exact Search | 03-09 · 03-10 | 설명 있음(양호) | 현행 유지 |
| 50 | 직렬화 보안(pickle) | 03-10 웹(`:38`) | 부분 | "남이 준 pickle은 실행 파일을 여는 것과 같다" 비유 |
| 51 | ZDR · 오남용 모니터링 | 02-09 · 셀15 | 설명 있으나 입문 범위 초과 | 심화 박스로 이동 |
| 52 | Cross-Encoder · ONNX | 03-14 웹(`:31-33`) | 설명 있음(양호) | 현행 유지 |
| 53 | 특성화(Characterization) 테스트 | 01-13(B) | 설명 있음 | 현행 유지 |

---

#### 6. 거대 코드 셀 (≥ 55줄) 목록과 분해 설계

##### 6-1. 기준 초과 셀 14개

| # | 위치 | 줄 수 | 내용 구성 | 분해 설계 (기술 깊이 유지) |
|---|---|---|---|---|
| 1 | `01-13 · 셀4` (`L87-154`) | 68 | dataclass·Protocol·외부 API 2종·어댑터 2종·루프 | 4셀: 규격 → 원본 응답 관찰 → 어댑터 1 → 어댑터 2 + 통일 루프 (C2-3) |
| 2 | `02-06 · 셀4` (`L146-208`) | 63 | 정규식·검증기·조립 함수·데이터·API 이중 루프·assert | 3셀 + 워밍업: 오프라인 검증기 테스트 → 지시문 출력 → API 루프(soft check) (C5) |
| 3 | `02-06 · 셀10` (`L467-522`) | 56 | 편향/균형 예시 루프 복붙 | 헬퍼 `count_elevated()`로 약 30줄 단일 셀 또는 2셀(데이터 / 비교) |
| 4 | `03-07 · 셀10` (`L313-374`) | 62 | 격자 실험 함수·2방식 호출·반례 단언 | 4셀 + 장난감 워밍업 (C12) |
| 5 | `03-13b · 셀10` (`L366-446`) | 81 | 평가셋 8문항 데이터 + 지표 함수 재정의 | 데이터 JSON 분리 + 지표 모듈 import → 약 10줄 (C17-4) |
| 6 | `03-13c · 셀2` (`L39-107`) | 69 | imports·코퍼스 사양·정제 함수·병합/청킹 루프 | 3셀: 사양 표 → 정제 함수+테스트 → 병합·청킹 (C18-2) |
| 7 | `03-13c · 셀12` (`L476-564`) | 89 | 평가셋 데이터·`find_chunk_id`·`eval_mode`·4모드·단언 | 데이터 JSON + 공용 평가 함수 → 25줄 1셀 + 결과 해석 1셀 (C18-4) |
| 8 | `03-14 · 셀2` (`L39-96`) | 58 | imports·청킹·평가셋 로드·하드코딩 정답표 | 정답표를 골든셋 JSON의 `expected_chunk_ids`로 일원화 → 약 20줄 |
| 9 | `03-14 · 셀4` (`L131-191`) | 61 | 지표 함수 재정의·Ranker·재정렬 함수·색인 | 지표 import 1줄 + 재정렬 함수 셀 + 색인 셀 (C19-3) |
| 10 | `03-14 · 셀10` (`L421-475`) | 55 | 후보 수집 함수·4파이프라인 루프·요약 | 2셀: `hybrid_rrf_candidates` 정의+단건 확인 → 4파이프라인 비교. 앙상블은 심화 박스 (C19-1) |
| 11 | `03-14b · 셀6` (`L194-273`) | 80 | 스키마 3종·base64·멀티모달 입력·API·표 조립·단언 | 5셀 (C20-2) |
| 12 | `03-14b · 셀8` (`L325-408`) | 84 | 로더 함수·차트 Doc·표 Doc·로딩 2회 | 3셀 (C20-3) |
| 13 | `03-15 · 셀10` (`L357-440`) | 84 | 세션·색인·체인·추적 실행·async 폴링·출력 | 5셀 + 동기 헬퍼화 (C21-3) |
| 14 | (경계 사례) `03-15 · 셀4` (`L128-178`) | 51 | 캐시 비용 계산 함수 + 2회 호출 | 기준 미달이지만 2셀(정적 접두사·단가 함수 / 2회 호출 실측) 권장 |

##### 6-2. 기준 근접(45~54줄) 및 앱 파일

| 위치 | 줄 수 | 권고 |
|---|---|---|
| `01-12 · 셀12` (`L420-472`) | 53 | Protocol+구현 3종 / Factory+register / 독립성 검증 3셀 |
| `01-15 · 셀2` (`L38-87`) | 50 | `run_git` 헬퍼 / `make_mini_ipynb` 헬퍼 2셀 |
| `01-15 · 셀4` (`L171-219`) | 49 | 3레인 3셀 (C3-3) |
| `02-09 · 셀10` (`L302-350`) | 49 | 루프 / DataFrame 출력·관찰 2셀 |
| `03-12 · 셀16` (`L596-644`) | 49 | 실험 셀인데 함수 정의 포함 → `run_lab_check`를 앞 셀로 |
| `03-12 · 셀8` (`L258-304`) | 47 | 3셀 (C16-2) |
| `03-13b · 셀4` (`L127-173`) | 47 | 토크나이저+테스트 / BM25 클래스 / IDF 관찰 3셀 |
| `apps/unit-02/03_first_chatbot.py` | 252 | 증분 4버전 (C9-4) |
| `apps/unit-03/01_rag_chatbot.py` | 507 | 앱 지도 + 증분 4버전 (C22) |

##### 6-3. 분해 공통 원칙

1. **한 셀 = 한 질문**: 셀 첫 줄 주석은 "이 셀이 답하는 질문"으로 씁니다(예: `# Q. 쪽 사이를 \n 으로 이으면 겹침이 쪽을 넘을까?`).
2. **정의 셀과 실행 셀 분리**: 함수 정의 셀 끝에는 API 없는 미니 테스트 1~2줄, 실행 셀은 호출과 관찰만.
3. **데이터는 파일로**: 15줄 이상의 평가셋·리터럴 데이터는 `data/eval/*.json`으로 옮기고 셀은 로드·검증만.
4. **반복 함수는 모듈로**: 2개 이상 노트북에서 재정의되는 함수(지표 6종, 머리글 정제, `rrf_fuse`)는 `langchain_lecture`로.
5. **실 LLM 출력에는 `assert` 대신 집계·경고**: 결정적 로컬 로직에만 `assert`.

---

#### 7. 구조적 · 횡단 이슈

##### 7-1. 정규식 누적 계단 — 미니 레슨 신설 권고
정규식이 01-11 → 02-06 → 03-05 → 03-07 → 03-12 → 03-13b에서 매번 한 단계씩 어려워지는데, 체계적으로 설명하는 곳이 없습니다. **Unit 02-06 직전 또는 01-11b 브리지에 "정규식 30분 미니 레슨"**(앵커·문자 클래스·수량자·그룹·비탐욕·`findall` 6개 + `regex101.com`류 시각화 도구 사용법)을 신설하면 C5·C16·C17이 동시에 완화됩니다.

##### 7-2. 지표 함수 3회 복붙과 하드코딩 정답표
- `hit_at_k`·`recall_at_k`·`reciprocal_rank_at_k` 등이 `03-13 · 셀6`, `03-13b · 셀10`, `03-14 · 셀4`에서 각각 재정의됩니다.
- 정답 chunk_id가 `03-13 · L104`, `03-14 · L70`에 하드코딩되어 있고, `03-13c`는 `find_chunk_id(source, must_have)` 탐색 방식을 써서 서로 다릅니다. 청킹 파라미터가 바뀌면 `..._c009` 같은 ID가 조용히 어긋납니다.
- **처방**: `langchain_lecture.retrieval_metrics` 모듈 + 골든셋 JSON에 `must_have` 문자열을 저장하고 ID는 실행 시 탐색.

##### 7-3. 실 LLM 출력에 대한 `assert` (불안정 셀)
`02-04 · 셀6/8`, `02-05 · 셀10`, `02-06 · 셀4`, `03-12 · 셀10/12/16`, `03-14b · 셀10/12`, `03-16 · 셀8`(`"7일" in turn2["answer"]`) 등은 모델 출력 문구에 `assert`를 겁니다. 모델 스냅샷이 바뀌면 학습자 화면에서 `AssertionError`가 나고, 학습자는 자기 실수로 오해합니다. **처방**: 통과율 집계 + "실패 시 이렇게 해석하세요" 안내.

##### 7-4. 배정 시간과 분량의 역상관
| 강의 | 배정 | 총 코드 | 최대 셀 | 시간당 코드 |
|---|---|---|---|---|
| 03-12 | **12h** | 254 | 49 | 21줄/h |
| 03-11 | 8h | 161 | 27 | 20줄/h |
| 03-13c | **2h** | 306 | 89 | **153줄/h** |
| 03-14b | **2h** | 330 | 84 | **165줄/h** |
| 03-01~04 | 각 2h (같은 날) | 626 | 34 | 78줄/h |

가장 무거운 두 강의 시간 밀도가 가장 가벼운 강의의 7~8배입니다. **처방**: 12강 12h → 8h, 11강 8h → 6h로 줄이고, 확보한 6h를 13c(+2h)·14b(+2h)·03-03~04 분리(+2h)에 재배분합니다.

##### 7-5. 블랙박스 공용 모듈
`load_manual_pages`·`split_manual_pages`·`format_docs_with_citations`·`NativeFAISSStore`·`SimpleBM25Retriever`·`reciprocal_rank_fusion`(`src/langchain_lecture/rag_baseline.py`)은 05강 이후 내부를 볼 기회가 없습니다. **처방**: 각 함수를 처음 import하는 노트북에 "소스 보기" 셀(`import inspect; print(inspect.getsource(split_manual_pages))`)을 둡니다.

##### 7-6. 문서 내부 모순 목록
| 모순 | 위치 A | 위치 B |
|---|---|---|
| 15강 Trace 조회 방식 | `unit-03/index.html:227` "동기 `Client.list_runs()`" | `15 · L416` `await ls_client.runs.query` |
| 선수지식 역전 없음 | `reading-guide.html:34` | 02-02(API), 03-03(dict 변환), 03-15(async) |
| 과정 A 12~13강 생략 가능 | `unit-01/index.html:99-101` | 02-07·02-08·02-09·03-13c (C2 표) |
| 레거시 래퍼 회피 | `03-14` "레거시 래퍼 없이 공식 Ranker" | 앱 `L14` `FlashrankRerank` |
| pickle 위험 회피 | `10-faiss-…html:38` | 앱 `L16` `langchain_community` `FAISS` |
| 11강 파일명 | `11_modules_typing_async_intro` | async 내용 0줄 |
| 14강 파일명 | `14_git_basics_branch_worktree` | worktree는 미리보기뿐 |
| 08·09강 범위 | `unit-02/index.html:191-196`, `reading-guide.html:79-80` | 실제 4~5개 주제 |
| 인과 마스크 수치 | `02-transformer-…html:153-157` 균등 25% | 같은 페이지 셀4 예시(분실해서 최대) |

##### 7-7. 표기·탐색 소소한 문제
- 웹 본문에서 "노트북 6번 셀", "노트북 7번 셀"(`02-transformer-…html:275`, `03-first-responses-api.html:290`)과 헤더 "(셀 N)" 번호 체계가 섞여 있습니다.
- `unit-01/index.html`의 이동 카드는 01~08강만 있고 09~15강 카드가 없습니다.
- `02b_streamlit_rerun_state.py:33` 등은 `use_container_width=True`(구식)를 쓰고, 다른 앱은 `width="stretch"`를 씁니다.
- `02_transformer_and_attention.ipynb` 마크다운 섹션 번호가 1 → 3으로 건너뜁니다.
- `10-streamlit-basics-text-display.html:86-130` 출력 블록에 ANSI 이스케이프와 로컬 사용자 홈 절대 경로가 노출되어 있습니다(배포 교재 품질·개인정보 측면에서 정리 권장).

---

#### 8. 우선순위 실행 로드맵

##### P0 — 학습 차단 요인 (1~2일)
| 작업 | 대상 | 예상 공수 |
|---|---|---|
| 03-15 `await` → 동기 `list_runs` + 폴링 헬퍼화 | C21 | 2h |
| 02-02 API 실험 셀 이동 또는 안내 박스 + 마스크 표 수정 | C4 | 1h |
| 03-03 셀14를 03-04 뒤로 이동 또는 안내 | C10 | 0.5h |
| 01-11b 브리지에 `@classmethod`·적층·`**`·`perf_counter`·`getattr` 추가 | C2 | 3h |
| 실 LLM `assert` → 집계·경고 전환(10여 곳) | §7-3 | 3h |
| 13c·14b 배정 시간 4h로 재조정(목차·reading-guide·웹 헤더) | §7-4 | 1h |
| §7-6 문서 모순 9건 정정 | §7-6 | 2h |

##### P1 — 절벽 완화 (1~2주)
| 작업 | 대상 |
|---|---|
| 01-11 2분할, 동적 임포트 → 진짜 파일 import | C1 |
| 01-13·01-15 셀 분할, 충돌 직접 해결 장면 추가 | C2, C3 |
| 02-06·02-07 워밍업 + 셀 분할 | C5, C6 |
| 02-08·02-09 분할(또는 심화 박스화) | C7, C8 |
| Streamlit 증분 앱 4버전, 출력 노이즈 정리 | C9 |
| 03-07·03-08·03-10·03-11 워밍업 셀 | C12~C15 |
| 거대 셀 14개 분해 | §6 |
| 03-16 앱 지도 + 정합성 결정 | C22 |

##### P2 — 구조 개선 (다음 개정판)
| 작업 | 대상 |
|---|---|
| 정규식 미니 레슨 신설 | §7-1 |
| `retrieval_metrics` 공용 모듈 + 골든셋 `must_have` 일원화 | §7-2 |
| 공용 모듈 "소스 보기" 셀 | §7-5 |
| 03-01~04 이틀 분산, 12강 시간 재배분 | C10, §7-4 |
| FreshMarket 도메인 카드 고정 | C11 |

---

#### 9. 부록

##### 9-1. `web/index.html` · `web/pre-mid/reading-guide.html` 관찰
- `web/index.html:25`는 "프로그래밍이 처음인 입문자도 첫날부터 차근차근"을 약속하고, `reading-guide.html:34`는 "선수지식 역전 없는 단계별 심화 … async/await 비동기 입문과 리듀서 기초도 독립 레슨으로 배정"을 약속합니다. Unit 01 과정 A는 이 약속을 지키지만, **02-02·03-03·03-15에서 역전이 발생**합니다(§7-6).
- `reading-guide.html:79-80`의 08·09강 제목이 실제 범위보다 좁게 적혀 있어 학습 계획 수립 시 시간 과소 추정을 유발합니다.
- `reading-guide.html:31`의 "과정 A는 01~11강 이수 후 곧바로 14~15강"은 C2의 공백을 고려하면 "단, 02-07 전에 브리지 보강 필요"라는 단서가 필요합니다.
- 두 페이지 모두 시수·편수·노트북 수 수치가 서로 일치하고, 단원 간 연결 설명(전반부 결정론적 RAG → 후반부 컨텍스트 엔지니어링)은 명료합니다.

##### 9-2. 잘 설계된 구간 (유지 권고)
- **U01-01~08**: 한 강 한 멘탈 모델, `❌ 재현 → ✅ 해결`, 실험 셀. 특히 05강(복사)·08강(가변 기본 인자)의 버그 재현 설계는 모범적입니다.
- **U02-07 셀4→셀6**: 로컬 4대 문법 → 7줄 첫 성공으로 성취감을 먼저 주는 순서.
- **U03-03 셀4**: 파이프 전에 3단계를 수동 실행해 타입 변화를 보여 주는 설계.
- **U03-06**: 분할기 한계 → 재귀 분할 → 겹침 → 메타데이터 상속의 점진적 구성.
- **U03-13 셀8**: 반례 단언 6종으로 지표 함수를 먼저 검증하는 TDD식 구성.
- 각 웹 페이지의 "개념 먼저 잡기" 비유, "입력 ↔ 출력" 카드, "초보자 단골 실수" 박스.

##### 9-3. 측정 원자료 (노트북별)

| 노트북 | 셀 | 코드 셀 | 총 코드 줄 | 최대 셀(1-기반) : 줄 |
|---|---|---|---|---|
| u01/01 | 16 | 8 | 136 | 셀12 : 22 |
| u01/02 | 16 | 8 | 148 | 셀16 : 28 |
| u01/03 | 16 | 8 | 142 | 셀16 : 25 |
| u01/04 | 16 | 8 | 151 | 셀8 : 33 |
| u01/05 | 16 | 8 | 144 | 셀16 : 29 |
| u01/06 | 16 | 8 | 114 | 셀16 : 28 |
| u01/07 | 16 | 8 | 145 | 셀16 : 35 |
| u01/08 | 16 | 8 | 154 | 셀16 : 28 |
| u01/09 | 16 | 8 | 246 | 셀12 : 42 |
| u01/10 | 14 | 7 | 184 | 셀12 : 41 |
| u01/11 | 16 | 8 | 208 | 셀14 : 44 |
| u01/12 | 14 | 7 | 246 | 셀12 : 53 |
| u01/13 | 16 | 8 | 284 | 셀4 : 68 |
| u01/14 | 10 | 5 | 123 | 셀10 : 34 |
| u01/15 | 10 | 5 | 162 | 셀2 : 50 |
| u02/01 | 10 | 5 | 88 | 셀8 : 22 |
| u02/02 | 14 | 7 | 126 | 셀12 : 24 |
| u02/03 | 16 | 8 | 153 | 셀14 : 29 |
| u02/04 | 10 | 5 | 111 | 셀6 : 26 |
| u02/05 | 14 | 7 | 152 | 셀10 : 32 |
| u02/06 | 14 | 7 | 233 | 셀4 : 63 |
| u02/07 | 12 | 6 | 116 | 셀8 : 31 |
| u02/08 | 18 | 9 | 198 | 셀6 : 27 |
| u02/09 | 18 | 9 | 251 | 셀10 : 49 |
| u02/10 | 8 | 4 | 60 | 셀4 : 20 |
| u02/11 | 8 | 4 | 63 | 셀6 : 23 |
| u02/12 | 8 | 4 | 63 | 셀6 : 24 |
| u02/13 | 8 | 4 | 64 | 셀4 : 23 |
| u03/01 | 18 | 9 | 165 | 셀4 : 32 |
| u03/02 | 16 | 8 | 157 | 셀10 : 30 |
| u03/03 | 16 | 8 | 131 | 셀10 : 32 |
| u03/04 | 16 | 8 | 165 | 셀14 : 34 |
| u03/05 | 18 | 9 | 207 | 셀2 : 37 |
| u03/06 | 16 | 8 | 144 | 셀12 : 31 |
| u03/07 | 16 | 8 | 208 | 셀10 : 62 |
| u03/08 | 16 | 8 | 120 | 셀16 : 20 |
| u03/09 | 16 | 8 | 117 | 셀10 : 27 |
| u03/10 | 16 | 8 | 170 | 셀12 : 36 |
| u03/11 | 16 | 8 | 161 | 셀6 : 27 |
| u03/12 | 16 | 8 | 254 | 셀16 : 49 |
| u03/13 | 16 | 8 | 213 | 셀6 : 42 |
| u03/13b | 16 | 8 | 326 | 셀10 : 81 |
| u03/13c | 14 | 7 | 306 | 셀12 : 89 |
| u03/14 | 14 | 7 | 271 | 셀4 : 61 |
| u03/14b | 14 | 7 | 330 | 셀8 : 84 |
| u03/15 | 14 | 7 | 278 | 셀10 : 84 |
| u03/16 | 12 | 6 | 113 | 셀2 : 26 |

> 참고: "최대 셀"은 줄 수 기준 첫 번째 최대 셀입니다. 위 표의 셀 번호는 1-기반이며, 0-기반 인덱스보다 1 큽니다.

---

*본 보고서는 강의 파일을 수정하지 않는 읽기 전용 감사 결과입니다. 모든 줄 번호는 2026-11-29 시점 작업 트리 기준입니다.*


## 부록 B. OPUS-SHARD-2 원문 (Unit 04~06) — 요약·선수 기준선·체계적 결함·선수지식·코드 벽 48개·로드맵·원자료

### OPUS-SHARD-2 · 난이도 절벽(Difficulty-Cliff) 정밀 감사 보고서 — Part A2 (`Unit 04 ~ Unit 06`)

> **대상**: 2027 한국경제신문 × 토스뱅크 LLM 개발자·엔지니어 과정 — `Unit 03 → Unit 04` 전환부 + `Unit 04`(12p/11nb) · `Unit 05`(14p/13nb) · `Unit 06`(11p/10nb) = **HTML 37페이지 · 노트북 34개 전수 정독** + `apps/unit-04/01_workflow_inspector.py`(736줄) · `apps/unit-05/01_langgraph_rag_app.py`(796줄) · `src/langchain_lecture/eval_utils.py`(2,308줄) 구조 분석
> **선수 확인**: `web/pre-mid/unit-01/11-modules-typing-async-intro.html`, `web/pre-mid/unit-03/16-streamlit-rag-chatbot.html` + `notebooks/unit-01~03` 전체 `grep` 교차검증
> **작성 원칙**: 읽기 전용 감사(코스 파일 무수정). 모든 수치는 노트북 JSON에서 스크립트로 직접 계측(셀 줄수 = `source` 줄 수, `idx` = 0-기반 노트북 셀 인덱스, `code#N` = N번째 코드 셀, `L` = 셀 내부 줄 번호). HTML 줄 번호는 원본 `.html` 파일 기준.
> **감사자 관점**: "파이썬 입문(과정 A) → Unit 03까지 완주한 학습자"가 처음 이 페이지를 열었을 때 어디서 멈추는가.

---

#### 0. 한눈에 보는 결론 (Executive Summary)

##### 0-1. 최악의 절벽 Top 10 (체감 충격 순)

| 순위 | 위치 | 절벽의 정체 | 한 줄 진단 |
|---|---|---|---|
| 1 | **`05-11` idx8 (242줄) → `05-12` idx6 (270줄)** | 복붙 벽(Copy-Paste Wall) | 진짜 새 코드는 ~30줄인데 270줄 속에 묻혀 학생이 "무엇이 바뀌었는지" 찾을 수 없음 |
| 2 | **`06-05` idx3 (111줄) / idx7 (140줄)** | 정규식 문법 절벽 | Unit 01의 `\d+` → 9줄짜리 중첩 화이트리스트 정규식 + 수동 `pos` 스캐너로 수직 상승. **웹 교재에는 이 두 셀이 아예 없음** |
| 3 | **`05-07` idx11 (85줄)** | 개념 과밀 | 체크포인터 + `thread_id` + `StateSnapshot` + **아직 배우지 않은 도구 호출(`@tool`/`bind_tools`/`ToolNode`/`tools_condition`)** + `interrupt_before` + 타임 트래블을 한 강의에 압축(신규 개념 ~13개) |
| 4 | **`04-05` → `04-06` (같은 27일차)** | 비동기 2단 점프 | 과정 최초의 `async/await`(Unit 01-11은 파일명과 달리 비동기 내용 0) 바로 다음 강의에서 `return_exceptions` + 클로저 + 코루틴 1회용성 + 지수 백오프 + Fail-Closed 집계를 한 번에 |
| 5 | **`06-03` idx5 (230줄)** | 선수 역전 + 평가 누수 | 05강에서 "직접 구현할" 평가기를 03강에서 블랙박스로 먼저 사용. `fixed` 프롬프트에 정답 쪽수(1·2쪽/2·3쪽)를 하드코딩해 놓고 "하드코딩 금지"를 가르침 |
| 6 | **`06-07` idx7 (274줄)** | 이름은 "Unit 05 CRAG", 실체는 다른 그래프 | 5노드(analyze_target 없음)·k=2→4·`abstain_metadata` — 학생이 05-12에서 만든 6노드 CRAG와 다름. 웹 교재엔 이 셀이 없음 |
| 7 | **`05-08` → `05-09`** | 비즈니스 규칙 절벽(+2.0) | 장난감 그래프 → 시행일 경계·ISO 문자열 사전순 비교·`AMBIGUOUS` 3상태·Chroma `$and` 필터가 동시에 |
| 8 | **`04-10` idx3 (191줄)** | 이름 바꾸기 + 벽 | 09강 코드를 **새 이름으로 재작성**(`EvaluationResult→EvalVerdict`, `missing_items→failed_rules`, `generate_draft→generate_copy` …) + 9-파라미터 루프 엔진 |
| 9 | **`05-13` → `06-01`** | 플랫폼 절벽(+1.5, 인덱스 대비 +3.0) | LangSmith 용어 체계·`@traceable`·`langsmith_extra`·비동기 `runs.query`·필터 DSL을 한 번에 + **숨겨진 로컬 폴백 몽키패치** |
| 10 | **`06-09`/`06-10`** | 핵심 알고리즘 은닉 | 강의의 주인공인 `SHIP/HOLD` 게이트(`evaluate_dev_gate` ~95줄)가 `eval_utils`에 숨어 있고 노트북은 호출만. 06-10의 "운영 중 신규 발견" REG01의 해결책이 06-09 프롬프트에 **이미 들어 있음** |

##### 0-2. 체계적(Systemic) 결함 8가지 — 개별 절벽보다 더 큰 문제

1. **복붙 재선언 누적**: `resolve_target_version`이 **6곳**(05-09, 05-10, 05-11, 05-12, 06-07, `apps/unit-05`)에 **3가지 문법 스타일**로 재등장. Unit 04에선 사용량 헬퍼가 4개 이름(`extract_usage`/`_usage_tokens`/`_usage_counts`/`_tokens`), 추출 스키마가 5개 이름(`NoticeRequirements`/`ExtractedRequirements`/`NoticeSpec`/`ExtractedSpec`(앱)/…), 토큰 경계 함수가 3가지 철자. → **진짜 신규 코드가 재선언 코드에 파묻혀** 벽(Wall-of-Code)의 70% 이상이 "이미 본 코드"입니다.
2. **가르친 도구를 캡스톤에서 버림**: 05-03에서 커스텀 리듀서(`append_unique`)를 가르쳐 놓고 05-11/12 CRAG는 `prev = list(state.get(...)); merge(...)`로 **수동 누적**. 04-05~08 병렬화·오케스트레이터는 04-11 인스펙터 앱에 **없음**(3/5 패턴만). 05-06/07 메시지·체크포인터·HITL은 05-13 앱에 **없음**(단일 턴).
3. **비결정적 LLM 출력에 하드 `assert`**: 34개 노트북에 `assert` 192개. 상당수가 LLM 답변 문자열·정확한 방문 경로·심사관 판정에 걸려 있어 **한 번 흔들리면 이후 셀이 전부 막힘**(학생은 "내가 뭘 잘못했지?"로 오인).
4. **웹 교재 ↔ 노트북 코드 괴리**: `≥55줄` 셀 48개 중 **13개가 웹 교재에 없음**(06-05의 정규식 엔진·인용 파서, 06-07의 274줄 CRAG, 06-09/10의 후보 생성기 등). 웹으로 예습하는 학생은 가장 어려운 코드를 처음 노트북에서 맞닥뜨림.
5. **평가 데이터 누수(Eval Leakage)를 시범**: 06-03 `fixed` 프롬프트, 06-08 `FIXED_SYSTEM_PROMPT`, 06-09/10 `PROMPT_SHIP`이 골든 문항의 정답 위치·필수 키워드를 프롬프트에 직접 주입. 06-05 `KEYWORD_SYNONYMS`에는 **holdout(Q09)에만 존재하는 `"20,000원"`** 항목이 있음. 같은 단원이 "holdout 열어 보지 마세요"를 경고 → **말과 코드가 반대**.
6. **비동기 안티패턴을 Unit 06이 재주입**: 04-05에서 "async 안에서 `time.sleep()` 금지"를 가르쳤는데 06-01/02/03의 최상위 `await` 폴링 루프 4곳이 `time.sleep(1.5)` 사용.
7. **숨겨진 마법(Hidden Magic)**: `configure_langsmith_session()`이 429 한도 초과 시 `langsmith` **비공개 내부(`_ls_ctx._GLOBAL_TRACING_ENABLED`)와 `Client.create_run` 등을 몽키패치**해 로컬 수집기로 대체하고, 직접 짠 필터 DSL 파서(`_match_prefix_filter`)로 `runs.query`를 흉내 냄 — 학생에게 **어느 모드인지 고지되지 않음**(Unit 06 HTML 전체에 `429`/`로컬 수집` 언급 0건).
8. **미설명 선수지식의 "지연 설명"**: 클로저는 04-06·05-03·06-07에서 계속 쓰이다가 **06-08에서야 처음 정식 설명**(Unit 01에선 과정 A가 건너뛰는 Track B 13강에만 존재).

##### 0-3. 절벽 지형 (체감 난이도 곡선)

```
난이도
 9 |                                                        ██(05-11)██(05-12)           ██(06-05)
 8 |                                                                                ██(06-03)      
 7 |               ██(04-06)              ██(05-07)  ██(05-10)               ██(06-01)        ██(06-07) ██(06-10)
 6 |       ██(04-02)    ██(04-08)██(04-10)       ██(05-05) ██(05-09)        ██(06-02)  ██(06-09)
 5 | ██(03-16) ██(04-04/05)██(04-09)██(04-11) ██(05-03/04)        ██(05-13)  ██(06-04) ██(06-06) ██(06-08)
 4 |    ██(04-01)██(04-03) ██(04-07)   ██(05-01/02)██(05-06)██(05-08)
 3 |                                                      (인덱스 페이지는 2.5~3.5 휴지기)
   +----------------------------------------------------------------------------------------------------
     U03→   Unit 04 (톱니형: 오르락내리락)    Unit 05 (Part2에서 연속 상승)        Unit 06 (고원 + 2개 봉우리)
```

- **Unit 04 = 톱니형**: 매 짝수 강의(02·06·08·10)가 솟고 홀수 강의(03·07·09)가 꺼짐 → 하루 2강 구조에서 **오후 강의가 항상 절벽**.
- **Unit 05 = 계단식 상승 후 붕괴**: 01~06 완만 → **07 급등** → 08 급락 → **09·10·11·12 4연속 상승(누적 +4.0)** → 13 급락.
- **Unit 06 = 고원(6.5 이상 7연속)**: 휴지기가 06-04·06-06뿐. 인지 피로 누적이 가장 큰 단원.

---

#### 1. 학습자가 Unit 04에 들고 오는 실제 선수지식 (Prerequisite Baseline)

`notebooks/unit-01~03` 전수 `grep` 결과(파일 수 기준):

| 구문 / 개념 | Unit 01 | Unit 02 | Unit 03 | Unit 04~06 최초 사용 | 판정 |
|---|---|---|---|---|---|
| `async def` / `await` / `asyncio` / `ainvoke` | **0** | **0** | **0** | 04-05 | ⚠️ `unit-01/11-modules-typing-async-intro`는 **파일명에 async가 있으나 본문에 비동기 내용 전무**(import·dotenv·TypedDict·dataclass·5종 읽기 문법만). Unit 04-05가 사실상 과정 최초의 비동기 |
| 클로저(중첩 함수가 바깥 변수 캡처) | Track B 13강만 | 0 | 0 | 04-06 idx9 L27 | ⚠️ 과정 A 학습자는 **13강을 건너뛰도록 안내됨**(unit-01/11 HTML L309-312) → 미학습 |
| `typing.Annotated`, `operator.add` | 0 | 0 | 0 | 05-03 | 05-03에서 처음·잘 설명됨 |
| 정규식 | `re.search/sub` + `\d+`만(11강 브리지) | `re.compile` 1 | `re.compile` 2, `findall` 1 | 04-01 idx5 L6 lookaround | ⚠️ lookaround·`re.escape`·`fullmatch`·중첩 비캡처 그룹은 전부 신규 |
| `Literal[...]` | 0 | 1 | 0 | 04-03 | 보통 |
| 제너레이터 표현식 `*(f(x) for x in ...)` | 컴프리헨션만 | — | — | 04-05 idx9 | ⚠️ 언패킹+제너레이터 동시 신규 |
| `TypedDict` | 11강(LangGraph 예고까지) | — | — | 05-01 | ✅ 좋은 다리 |
| `@traceable` | 11강 브리지(데코레이터 개념) | — | 15·16강 사용 | 06-01 | ✅ 사전 노출 있음 |
| `RunnableParallel`/`RunnablePassthrough.assign` | — | — | 04·11·15강 | 06-07 | ✅ |
| Chroma `$and` 메타데이터 필터 | — | — | 10·11강 | 05-09 | ✅ |
| `with_structured_output` | — | 0 | 03강 등 | 05-04 | ✅ (단, Unit 04의 `responses.parse(text_format=)`와 동등성은 미언급) |
| pandas `groupby().agg(named=)`, `~bool_series`, `merge(suffixes=)` | — | 일부 | 일부 | 06-04/06-07 | ⚠️ 고급 pandas는 미설명 |
| `st.session_state`, `st.cache_resource`, `AppTest` | 1 | 1 | 2 | 04-11/05-13 | ✅ |

**전환부(Unit 03 → Unit 04)의 3중 패러다임 스윙**: Unit 03-16은 LangChain(`ChatOpenAI` + LCEL + `@traceable`) 완성형 앱으로 끝나는데, Unit 04는 **원시 OpenAI SDK(`client.responses.parse/create`)로 회귀**, Unit 05는 다시 **LangChain + LangGraph**, Unit 06은 **LangSmith SDK + 비동기 클라이언트**. 각 전환 지점에 "왜 SDK를 바꾸는가 / 무엇이 1:1 대응되는가" 대응표가 없습니다(예외: `unit-05/index.html` L55-105의 U03/U04/U05 비교표는 훌륭한 다리 — 이런 표가 강의 단위로 필요).

---

#### 2. 강의별 난이도 표 (37페이지 전수)

- **체감 난이도**: 신규 개념 수 × 추상화/마법 정도 × 최대 셀 크기 × 미설명 선수지식 의존 × LLM 비결정성 디버깅 부담을 종합한 1.0~10.0 주관 척도(Unit 03-16 = 5.0 기준점).
- **Δ**: 직전 페이지 대비. 인덱스 페이지 직후 강의는 `(직전 실습 강의 대비)`를 괄호로 병기.
- **최대 셀 / 총 코드**: 노트북 코드 셀 기준 줄 수(인덱스 페이지는 노트북 없음).
- **🔺 = Δ ≥ +1.5 또는 인지 과부하 판정**

**단원 합계**: Unit 04 코드 2,774줄(≥55줄 셀 15개) · Unit 05 코드 3,360줄(≥55줄 셀 16개) · Unit 06 코드 3,208줄(≥55줄 셀 17개).

> *(샤드 2 §2 표 본문 → 본문 §3-4~§3-6 통합 표로, §3 C-01~C-18 → 본문 "절벽 해부"로 이관)*

#### 4. 체계적 결함 상세 (교차 단원)

##### 4-1. 재선언(Re-declaration) 인벤토리 — 벽의 정체

| 대상 | 재등장 위치 | 변형 | 영향 |
|---|---|---|---|
| `resolve_target_version` | 05-09 idx6 · 05-10 idx4 · 05-11 idx6 · 05-12 idx4 · 06-07 idx7 · `apps/unit-05` L72 | ① `if/return`(09) ② 중첩 삼항(10·11·12) ③ 축약 메시지(06-07) | 같은 함수를 매번 다시 읽고 다른 함수로 인식 |
| `QueryTarget`/`GradeDocument`/`EvidenceSufficiency`/`RewrittenQuery` | 05-09~12, 06-07, 앱 | `Field(description=)` 문구가 매번 다름 | "어느 프롬프트가 정본인가?" 불명 |
| LCEL 체인 4~5개 | 05-10, 05-11, 05-12, 06-07(클로저), 앱 | 프롬프트 예시 문장이 조금씩 다름 | 성능 차이 원인 추적 불가 |
| 토큰 사용량 헬퍼 | 04-01 `extract_usage` · 04-08 `_usage_tokens` · 04-10 `_usage_counts` · 04-11 `_tokens` · 앱 `_token_counts` | 반환형 dict ↔ tuple | 이름 기억 부담 |
| 추출 스키마 | `NoticeRequirements`(04-01) · `ExtractedRequirements`(04-02) · `NoticeSpec`(04-11) · `ExtractedSpec`(앱) | 필드명도 `target_members`↔`audience`, `required_tokens`↔`must_include` | 개념 연속성 단절 |
| 토큰 경계 함수 | `quick_check` 인라인(04-01) · `contains_exact_token`/`isalnum`(04-02) · `_contains_token`/`re.match`(04-09·10) · `contains_exact_token`/`re.match`(04-11) | 3가지 구현 | "어느 게 맞는 거지?" |
| 평가 결과 스키마 | `EvaluationResult`(04-09) → `EvalVerdict`(04-10) | 필드명 3개 변경 | C-05 참조 |
| `build_candidate` + `PROMPT_*` | 06-08(`make_rag_target`) · 06-09 · 06-10 | 06-09/10 완전 복붙 | 06-10 idx3 60줄 중 100% 중복 |
| `ensure_langsmith_dataset`/`build_example_payload` | 06-04 노트북 정의 + `eval_utils` | 두 벌 | 수정 시 드리프트 |

**권고**: Unit 04용 `workflow_lab.py`, Unit 05용 `crag_lab.py`를 `rag_baseline.py`처럼 두고, 각 강의는 "**처음 등장할 때만 전체 코드, 이후엔 import + 변경분**" 규칙. 이 하나로 ≥55줄 셀 48개 중 **약 20개가 55줄 미만**으로 내려갑니다(§7 표의 "복붙 비중" 열 참조).

##### 4-2. 하드 `assert` 남용 — 비결정성의 "가짜 실패"

- 34개 노트북 `assert` **192개**. 결정론적 검증(정규식 반례, 순수 함수, 데이터셋 개수)은 훌륭하지만, 다음 유형은 학생 환경에서 흔들립니다.
  - LLM 답변 부분문자열: 04-04 idx9("예약 변경 접수 절차를 안내해 드립니다 (시연용 모의 응답)" in reply), 05-11 idx10/12, 05-12 idx8/10/12, 05-13 idx10
  - 정확한 방문 경로 리스트: 05-11 idx10·idx14, 05-12 idx8, 05-13 idx6
  - LLM 분류/추출 결과: 04-07 idx7(`len(tasks) > MAX_WORKERS`), 05-09 idx8(6/6), 05-10 idx8/10
  - 심사관 판정: 06-06 idx7(6/6)
  - 피드백 루프 통과: 04-09 idx9, 04-10 idx5(4개 stop_reason)
- **처방(일괄 규칙)**: LLM 의존 검증은 `def soft_check(cond, msg): print(("✅ " if cond else "⚠️ [LLM 변동 가능] ") + msg)`로 바꾸고, 셀 끝에 "일치율 n/N" 출력. 결정론적 assert는 유지. 교재 상단에 "⚠️ 표시는 모델 응답에 따라 달라질 수 있으며 실패해도 다음 셀 진행 가능" 범례.

##### 4-3. 웹 교재 미수록 대형 셀 (≥55줄) — 13개

| 강의 | 셀 | 줄 | 내용 |
|---|---|---|---|
| 04-02 | idx7 code#4 | 86 | 01강 개명 재선언 + `run_prompt_chain` |
| 04-06 | idx3 code#2 | 93 | 비동기 검토 워커 3종 |
| 04-11 | idx5 code#3 | 113 | 3단계 트레이스 체인 |
| 05-10 | idx4 code#2 | 75 | 스키마·State·판별 함수 재선언 |
| 05-12 | idx4 code#2 | 81 | CRAG 스키마·State |
| **06-05** | **idx3 code#2** | **111** | **화이트리스트 보류 정규식 엔진** |
| **06-05** | **idx7 code#4** | **140** | **4요소 인용 파서 + citation_accuracy** |
| 06-07 | idx1 code#1 | 65 | import 벽 + 데이터셋 고정 |
| **06-07** | **idx7 code#4** | **274** | **평가용 CRAG 그래프 빌더** |
| 06-09 | idx1 code#1 | 60 | import 벽 |
| 06-09 | idx5 code#3 | 63 | 후보 3종 생성기 |
| 06-10 | idx1 code#1 | 71 | import 벽 + 데이터셋 3종 |
| 06-10 | idx3 code#2 | 60 | 후보 생성기(복붙) |

→ 처방: 최소한 06-05 두 셀과 06-07 CRAG는 웹에 "접이식(details) 전체 코드 + 핵심 20줄 발췌"로 수록.

##### 4-4. "가르치고 버리기" 목록

| 가르친 곳 | 버린 곳 | 처방 |
|---|---|---|
| 05-03 커스텀 리듀서·`operator.add` | 05-11/12 수동 누적(`prev = list(state.get(...))`) | C-12 처방 3 |
| 05-04 "경로표를 명시하라" | 05-07 `tools_condition`(숨은 라우터) | C-09 처방 3 |
| 05-09 `AMBIGUOUS` 날짜 규칙 | 06-09/10 `"2026" in q → v2.0` | C-18 처방 2 |
| 04-05 `time.sleep` 금지 | 06-01/02/03 폴링 | C-13 처방 2 |
| 04-05~08 병렬·오케스트레이터 | 04-11 앱(3패턴만) | C-06 |
| 05-06/07 메시지·체크포인터·HITL | 05-13 앱(단일 턴) | 05-13 앱에 `thread_id` 사이드바 + 멀티턴 옵션 |
| 06-08 단일 변수 원칙 | 05-11 1차/2차 동시 변경(이미 지나간 강의) | C-12 처방 4 |
| 06-05 "holdout 보지 마라" | 06-05 `KEYWORD_SYNONYMS["20,000원"]`(holdout Q09 전용 값), `"밀봉"`(holdout Q10 키워드) | 동의어 사전은 dev+합성 픽스처에서 근거가 확인된 항목만, 출처 주석 표기 |
| 06-03 "하드코딩 금지" | 06-03/08/09/10 프롬프트에 문항별 정답 위치·키워드 | C-15 처방 3, C-18 처방 3 |

##### 4-5. 하루 2강 구조의 "오후 절벽" 패턴 (Unit 04)

| 일차 | 오전 | 오후 | Δ(오전→오후) |
|---|---|---|---|
| 25일 | 04-01 (4.0) | 04-02 (5.5) | +1.5 |
| 26일 | 04-03 (4.0) | 04-04 (5.0) | +1.0 |
| 27일 | 04-05 (6.0) | **04-06 (7.5)** | **+1.5 (비동기 첫날)** |
| 28일 | 04-07 (4.5) | 04-08 (6.5) | +2.0 |
| 29일 | 04-09 (5.0) | 04-10 (6.5) | +1.5 |

→ 오후 강의마다 오전 내용의 "실전·장애·통합"이 몰림. 처방: 오후 강의 첫 15분을 **오전 코드 복기용 "워밍업 셀"**(오전 핵심 함수 호출 1~2회 + 예측 퀴즈)로 고정.

---

#### 5. 미설명 선수지식 인벤토리 (Unexplained Prerequisites)

> "최초 사용 위치"에서 설명이 없거나 불충분한 구문만. ✅=동일 강의 내 충분한 설명, ⚠️=부족, ❌=없음.

| # | 구문 / 개념 | 최초 사용 | 설명 위치 | 판정 | 처방 |
|---|---|---|---|---|---|
| 1 | 정규식 부정 전·후방탐색 `(?<!…)`, `(?!…)` | 04-01 idx5 L6 | 04-02 idx4 md(1문장) | ⚠️ | 04-01에 2줄 데모 or 04-02 워밍업 셀(C-02) |
| 2 | `re.escape` | 04-02 idx5 L14 | 없음 | ❌ | 1줄 주석: "`25,000원`의 `,`·`.` 같은 특수문자를 문자 그대로 취급" |
| 3 | 중첩 제너레이터 `all(any(... for ...) for ...)` | 04-02 idx5 L25 | 없음 | ❌ | 이중 for 루프 버전과 나란히 |
| 4 | `getattr(obj, "x", 0) or 0` | 04-01 idx5 L28-33 | 없음 | ⚠️ | "속성이 없거나 None이면 0" 주석 |
| 5 | Pydantic `model_copy(update=…)` | 04-02 idx9 L17 | 없음 | ❌ | 1줄 팁 |
| 6 | Pydantic `Field(ge=, le=)`, `model_fields` | 04-03 idx5 | 부분 | ⚠️ | — |
| 7 | 함수 객체를 dict 값으로(1급 함수) | 04-04 idx5 | HTML L175 ✅ | ✅ | — |
| 8 | 코루틴·이벤트 루프·`await` | 04-05 | 04-05 ✅ | ✅ (단, 과정 첫 등장) | Unit 01-11 파일명/내용 정합화 or 05 앞 브리지 |
| 9 | 제너레이터 표현식 + `*` 언패킹 | 04-05 idx9 | 04-05 idx8 md ✅ | ✅ | — |
| 10 | `async with` (비동기 컨텍스트 매니저) | 04-05 idx15 | Semaphore 비유만 | ⚠️ | "들어갈 때 획득, 나올 때 반납을 자동으로" 1줄 |
| 11 | **클로저**(중첩 함수의 바깥 변수 캡처) | **04-06 idx9 L27** | **06-08 idx2(!)** | ❌→지연 | 04-06 다리 셀(C-03 처방 3) |
| 12 | `asyncio.create_task` | 04-06 idx6 md | 없음 | ❌ | 언급 삭제 or 각주 |
| 13 | `tuple[str, ...]`(Ellipsis 가변 길이 튜플 타입) | 04-06 idx11 L3 | 없음 | ❌ | 주석 or 타입 단순화 |
| 14 | 유니온 타입 `A | B | C` 매개변수 + `isinstance` 분기 | 04-06 idx11 L4-12 | 없음 | ⚠️ | 타입 하나로 통일 |
| 15 | 집합 차집합·`sorted(set - set)` | 04-06 idx11 L8-9 | 없음 | ⚠️ | 1줄 |
| 16 | `random.uniform`·지터 | 04-06 idx9 L13 | md ✅ | ✅ | — |
| 17 | `chr(10)`(f-string 내부 줄바꿈 우회) | 04-11 idx5 L109 | 없음 | ❌ | `.replace("\n", " ")`를 변수로 빼서 사용 |
| 18 | `runpy.run_path` / `importlib.util.spec_from_file_location`+`sys.modules` | 04-11 idx7 / 05-13 idx2 | 짧은 주석 | ⚠️ | 둘 중 하나로 통일 + "숫자로 시작하는 파일명은 import 불가" 설명 |
| 19 | `OpenAI(timeout=, max_retries=0)` 컨텍스트 매니저, `store=False` | 앱 L713, L199 | HTML 04-11 L373 일부 | ⚠️ | 06강 재시도와의 관계(`max_retries=0`이면 SDK 자동 재시도 끔) 설명 |
| 20 | `typing_extensions.TypedDict` vs `typing.TypedDict` | 05-01 idx3 | 없음 | ⚠️ | "구버전 호환·LangGraph 권장" 1줄 |
| 21 | `NotRequired`, `__required_keys__`/`__optional_keys__` | 05-01 | ✅ | ✅ | — |
| 22 | `{**a, **b}` 병합 | 05-01 idx5 | 주석 ✅ | ✅ | — |
| 23 | **"초기 입력도 리듀서를 통과"** | 05-03 이후 전 강의 | 없음 | ❌ | C-07 처방 2 |
| 24 | **병렬 노드 동시 쓰기 → 리듀서 필수** | Unit 05 전체 | 없음 | ❌ | C-07 처방 3 |
| 25 | `RunnableConfig` 자동 주입(2번째 매개변수) | 05-05 idx3 L16 | 주석 1줄 | ⚠️ | C-08 |
| 26 | `@tool`, `bind_tools`, `tool_calls`, `ToolNode`, `tools_condition`, `ToolMessage` | 05-07 idx11 | "Unit 08-01에서 심화" | ❌(선사용) | C-09 |
| 27 | `next(genexpr)` 첫 원소 관용구 | 05-07 idx13 | 없음 | ⚠️ | 1줄 |
| 28 | `config={"configurable": {"thread_id": …}}` 중첩 구조 | 05-07 idx5 | ✅ | ✅ | — |
| 29 | ISO 날짜 문자열 사전순 비교의 성립 조건 | 05-09 idx6 L20 | 주석 1줄 | ⚠️ | C-10 진리표 셀 |
| 30 | 해시 가능(hashable)·`set`에 넣을 키 튜플 | 05-11 idx4 `_doc_key` | 주석 ✅ | ⚠️ | "Document는 dict를 품고 있어 set에 못 넣는다" 실패 데모 2줄 |
| 31 | `langsmith_extra`(시그니처에 없는 키워드 인자) | 06-01 idx5 | md ✅(기능) | ⚠️ | "`@traceable`이 함수에 몰래 추가해 주는 인자" 원리 1줄 |
| 32 | 전위 표기 DSL `and(has(...), eq(...))` | 06-01 idx11(`has`) → 06-02 | 06-02 idx8 ✅ | ⚠️ | C-14 |
| 33 | pandas named aggregation + `~bool_series` | 06-04 idx3 | 없음 | ❌ | 2줄 주석 or `value_counts`로 단순화 |
| 34 | SHA-256 해시·`json.dumps(sort_keys=True)` 결정성 | 06-04 idx7 | md(지문 비유) ✅ | ⚠️ | `sort_keys`가 왜 필요한지 1줄 |
| 35 | `types.SimpleNamespace` | 06-05 | ✅ | ✅ | — |
| 36 | 중첩 비캡처 그룹·선택 그룹·`compiled.match(s, pos)` 스캐너 | 06-05 idx3 | 없음 | ❌ | C-16 |
| 37 | LangSmith 평가자 계약 `(run, example) -> {key, score, comment}` | 06-05 | ✅ | ✅ | — |
| 38 | `UsageMetadataCallbackHandler`·`config={"callbacks":[cb]}` | 06-06 idx5 | 없음 | ⚠️ | 콜백 = "실행 중 이벤트를 받아 적는 기록원" 1줄 |
| 39 | `evaluate()` 결과 `item["evaluation_results"]["results"]` | 06-07 idx13 | 없음 | ❌ | C-17 미니 셀 |
| 40 | `df.apply(f, axis=1)` 튜플 반환 → 리스트 언집 | 06-08 idx9 | 없음 | ⚠️ | 1줄 |
| 41 | MRR@K의 K 절단 효과(k=2 vs k=5 비교 시) | 06-08 | 없음 | ⚠️ | "MRR@2와 MRR@5는 상한이 달라 직접 비교 시 주의" |
| 42 | p95 지연 | 06-08 idx10 md | **계산 코드 없음** | ❌ | 계산 추가 or 언급 삭제(n=8에선 무의미하다고 명시) |
| 43 | 로컬 폴백 수집기·몽키패치 | 06-01~ 전부 | 없음 | ❌ | C-13 처방 1 |

---

#### 6. 코드 벽(Wall-of-Code) 전수 목록 — `≥55줄` 셀 48개와 분해 청사진

> **복붙 비중**: 이전 강의/같은 강의에 이미 존재하는 코드 비율(감사자 추정). **목표**: 분해 후 각 셀 ≤ 40줄(개념 1개/셀).

##### 6-1. Unit 04 (15개)

| # | 위치 | 줄 | 복붙 비중 | 분해 청사진 |
|---|---|---|---|---|
| 1 | 04-01 idx11 code#6 | 66 | 0% | ① `step2_write`(20) ② `step3_kakao_summary`(15) ③ `run_two_step_chain`+3회 루프(30) |
| 2 | **04-02 idx5 code#3** | **107** | 0% | C-02: 워밍업(10) → 경계 함수+반례(20) → 극성 함수(25, 리스트의 리스트) → 스펙·감사·메타테스트(45) |
| 3 | 04-02 idx7 code#4 | 86 | ~70% | 01강 함수 import + `run_prompt_chain`만(25). `RAW_REQUEST` 변경 주석 |
| 4 | **04-04 idx3 code#2** | **115** | ~60% | 03강 스키마/지시문 import → `_has_value`+`compute_missing_info`+로컬 assert(45) |
| 5 | 04-04 idx5 code#3 | 96 | ~50%(자기복제) | `make_handler(role_instructions)` 팩토리(15) + `HANDLER_SPECS` dict(20) + `handle_clarification`(25) |
| 6 | 04-06 idx3 code#2 | 93 | ~65%(자기복제) | C-03 처방 5: `REVIEW_SPECS` + 단일 `review()`(35) + `with_fault` 래퍼(10) |
| 7 | **04-06 idx9 code#5** | **114** | 0% | C-03 처방 4: 백오프 관찰(10) / 1차 병렬·분류(35) / 부분 재시도·assert(40) |
| 8 | **04-06 idx11 code#6** | **112** | 0% | C-03 처방 6: 집계기(45) / 출력(10) / 오프라인 테스트(30) / 실호출 영구 실패(15, 선택) |
| 9 | 04-08 idx5 code#3 | 71 | 0% | ① `run_worker`(30) ② 블록 조립 헬퍼 `format_blocks()`(15) ③ `synthesize_results`(25) |
| 10 | 04-08 idx7 code#4 | 55 | ~15% | `clamp_plan` 재사용으로 45줄 |
| 11 | 04-09 idx5 code#3 | 64 | ~10% | ① 하드 규칙 `hard_checks(draft, …)`(25) ② LLM 채점+오버라이드(35) |
| 12 | **04-10 idx3 code#2** | **191** | **~58%** | C-05: 09강 이름 유지 + 계측 래퍼(25) / 골격 2조건(40) / +정체(10) / +예산(10). `validate_constraints`를 0번 셀로 |
| 13 | 04-10 idx5 code#3 | 69 | 0% | 시나리오 4개를 `SCENARIOS` 리스트 + 루프(30) / 출력·assert(20) |
| 14 | 04-11 idx3 code#2 | 78 | ~45% | 트레이스 스키마(20) / 신호 점검(앱에서 import) / 최초 누락 탐지(15) |
| 15 | **04-11 idx5 code#3** | **113** | ~35% | `record_step(steps, no, name, resp, t0, text, kws)` 헬퍼(20)로 3단계 각 8줄 → 체인 함수 40줄 + 실행(20) |

##### 6-2. Unit 05 (16개)

| # | 위치 | 줄 | 복붙 비중 | 분해 청사진 |
|---|---|---|---|---|
| 16 | 05-02 idx11 code#6 | 58 | ~20% | State+노드(25) / 빌드+stream(25) |
| 17 | 05-04 idx3 code#2 | 61 | 0% | 노드 2개(25) / 라우터+조건부 간선+Mermaid(30) |
| 18 | 05-04 idx7 code#4 | 91 | 0% | 분류 스키마+노드(35) / 정적 핸들러 3개(20) / 라우터+빌드(30) |
| 19 | **05-05 idx5 code#3** | **125** | 0% | C-08: State+프롬프트(35) / 노드 3개, `next_action` 기록(55) / 빌드(20) + `make_init` 헬퍼 |
| 20 | 05-07 idx11 code#6 | 85 | 0% | C-09: 도구 없는 HITL 워밍업(20) 선행 → 도구 정의(25) / 그래프+중단(25) / 재개(15) + 거절 셀(12) |
| 21 | 05-09 idx6 code#3 | 57 | 0% | 진리표 셀(6) 선행 → 함수(35) / 단위 테스트(20) |
| 22 | 05-09 idx8 code#4 | 56 | 0% | 스키마+체인(35) / 자연어 6건 소프트 체크(20) |
| 23 | 05-09 idx10 code#5 | 68 | 0% | `build_chroma_filter`+4입력 표(25) / 노드 2개+빌드(40) |
| 24 | 05-10 idx4 code#2 | 75 | ~60% | `crag_lab` import → 신규 스키마 2개 + State(30) |
| 25 | **05-10 idx6 code#3** | **158** | ~35% | C-11: 체인 3개(50) / `grade_one_doc` 헬퍼(30) / `grade_docs_node`(35) / 빌드(15) |
| 26 | 05-10 idx10 code#5 | 58 | ~40% | `make_state()` 헬퍼로 30줄 |
| 27 | 05-11 idx6 code#3 | 92 | ~70% | `crag_lab` import → `RewrittenQuery`+`rewriter_chain`+샘플 2회(35) |
| 28 | **05-11 idx8 code#4** | **242** | **~65%** | C-12: 증분 셀 — 리듀서로 State 재정의(20) / `rewrite_query_node`(15) / 2차 `retrieve`(15) / 라우터+간선 추가(15) |
| 29 | 05-12 idx4 code#2 | 81 | ~95% | `crag_lab` import + `outcome` 필드 추가 diff(10) |
| 30 | **05-12 idx6 code#3** | **270** | **~85%** | C-12: `abstain_response`(12) / 라우터 3분기 diff(10) / `generate` 출처 표기 변경(20) / `AMBIGUOUS` 이중 검색 diff(15) |
| 31 | 05-12 idx8 code#4 | 57 | ~50% | `run_crag`는 `crag_lab.make_init_state` 사용(10) + 시나리오 루프(25) |

##### 6-3. Unit 06 (17개)

| # | 위치 | 줄 | 복붙 비중 | 분해 청사진 |
|---|---|---|---|---|
| 32 | 06-01 idx5 code#3 | 75 | 0% | `MINI_GUIDE_DB`를 `data/`로 이동 or 별도 셀(25) / 자식 Span 2개(20) / Root+실행(30) |
| 33 | 06-01 idx11 code#6 | 56 | 0% | `wait_for_roots()` 헬퍼(15, 06-01~03 공유) / 트리 복원(30) |
| 34 | 06-03 idx3 code#2 | 70 | 0% | 스펙 2개(25) / `_safe_search`(15) / 인용 계약 사전 확인(25) — 06-05 선행 시 축소 |
| 35 | **06-03 idx5 code#3** | **230** | ~10% | C-15: 검색(30) / 생성(15, 프롬프트 상수 분리) / 진단 순수함수+테스트(50) / 오케스트레이션(30, `spec` 1인자) |
| 36 | **06-03 idx11 code#6** | **100** | ~30% | fixed 실행 2건(15) / 비교표(25) / 트리 조회(`wait_for_roots` 사용, 25) |
| 37 | 06-04 idx7 code#4 | 75 | ~100%(eval_utils 중복) | ① 페이로드(15) ② "현재 vs 기대" diff 계획 계산(25, 순수) ③ 적용(20) ④ 검증+지문(15) |
| 38 | **06-05 idx3 code#2** | **111** | ~100%(eval_utils 중복) | C-16: 문자열 화이트리스트 개념 셀(15) / 정규식 미니 문법(15) / 엔진은 import + 심화 펼침 |
| 39 | 06-05 idx5 code#3 | 59 | ~100% | 동의어 사전(10, 출처 주석) / 평가자(25) / 반례 5종(20) |
| 40 | **06-05 idx7 code#4** | **140** | ~100% | 규칙 표(md) → `_bad` 헬퍼로 `parse_citations`(35) / `_parse_page_field`(30) / `citation_accuracy`(40) |
| 41 | 06-06 idx7 code#4 | 78 | 0% | 문맥 상수(15) / 시나리오 6종 리스트(40) / 실행·일치율(20) |
| 42 | 06-07 idx1 code#1 | 65 | ~70% | `import langchain_lecture.eval_utils as ev` + 데이터셋 고정 헬퍼 `ev.pin_dataset("dev")`(20) |
| 43 | **06-07 idx7 code#4** | **274** | **~85%** | C-17: `crag_lab.build_crag_graph(variant="eval_v2")` import(5) + 타깃 래퍼(25) + 변경점 표(md) |
| 44 | 06-08 idx9 code#5 | 61 | 0% | `to_eval_df`(25) / `classify_delta`+VETO 단위 테스트(30) |
| 45 | 06-09 idx1 code#1 | 60 | ~70% | `ev` 별칭 import + `ev.pin_dataset`(15) |
| 46 | 06-09 idx5 code#3 | 63 | 0%→06-10에서 복제됨 | 프롬프트 3종 상수(20) / `build_candidate`(35, `resolve_target_version` 재사용) |
| 47 | 06-10 idx1 code#1 | 71 | ~75% | `ev` 별칭 + `ev.pin_dataset` ×2(15) |
| 48 | 06-10 idx3 code#2 | 60 | **100%** | 06-09에서 import(공용 모듈 `gate_lab.py`) — 0줄 |

##### 6-4. 대표 분해 청사진 상세 (Top 4)

**(A) `05-11 idx8` 242줄 → 4개 증분 셀 (~65줄)**

```text
[셀 8-1] "03강 리듀서를 꺼낼 시간" (20줄)
  class RetryRAGState(CRAGBaseState):            # crag_lab의 10강 상태 상속
      search_query: str
      retry_count: int
      max_retries: int
      rewrite_strategy: str
      filtered_docs: Annotated[List[Document], merge_unique_docs]   # ← 05-03 커스텀 리듀서!
      grade_logs: Annotated[List[dict], operator.add]
      round_pages: Annotated[List[dict], operator.add]
  # → grade_docs_node는 이번 라운드 통과분만 반환하면 엔진이 병합

[셀 8-2] rewrite_query_node (15줄) + 단독 호출 테스트 2줄
[셀 8-3] retrieve_node 2차 분기 diff (15줄)  # retry_count>0 일 때만 필터+k 확장
[셀 8-4] 라우터 + builder 추가 간선 (15줄)  # add_conditional_edges / add_edge("rewrite_query","retrieve")
[셀 8-5] (선택) ablation 3조건 표 (20줄)    # 재작성 기여 vs 필터+k 기여 분리
```

**(B) `06-05 idx3` 111줄 → 개념 우선 3단**

```text
[셀 3-1] 정규식 없는 화이트리스트 (15줄)
  ALLOWED = ["제공된 문서에서 확인할 수 없어 답변을 보류합니다.",
             "자세한 사항은 고객행복센터로 문의해 주세요."]
  def is_pure_abstain(ans): rest = ans
      for s in ALLOWED: rest = rest.replace(s, "")
      return rest.strip() == ""
  # 반례 3개: 정상 / "다만 4,900원" 사족 / 빈 답변

[셀 3-2] 변형 허용을 위한 정규식 미니 문법 3개 (15줄)
  (?:A|B) · X? · \s*  →  re.fullmatch(r"답변을?\s*보류(?:합니다|하겠습니다)\.?", s)

[셀 3-3] 실전 엔진 가져오기 + 반례 회귀 (15줄)
  from langchain_lecture.eval_utils import validate_canonical_abstention, check_abstention_contract
  [심화 펼침] 9줄 정규식 원문 + 줄별 "허용 표현 예시" 표
```

**(C) `04-06 idx9` 114줄 → 관찰 → 분류 → 재시도**

```text
[셀 9-0] 클로저 다리 (12줄)        # make_counter() / nonlocal
[셀 9-1] 백오프 관찰 (10줄)        # for a in range(4): print(a, compute_backoff_delay(a))
[셀 9-2] 1차 병렬 + 분류 (35줄)    # make_tracked(name, fn) 팩토리 1개, return_exceptions=True, isinstance
[셀 9-3] 실패분만 재시도 (40줄)    # retry_map = {n: (lambda n=n: make_tracked(n, ...)(False))}  ← 기본 인자 바인딩까지 시연
```

**(D) `06-03 idx5` 230줄 → 순수 진단 함수 분리**

```text
[셀 5-1] PROMPTS = {"injected_misread": "...# ⚠️ 고장 주입", "retrieval_miss": "...", "fixed": "원칙형(문항 정답 미포함)"}
[셀 5-2] retrieve_chunks(question, mode, spec) (30줄)
[셀 5-3] generate_answer(question, docs, mode, spec) (15줄)
[셀 5-4] diagnose(answer, evidence_set, spec) — 순수 함수 + LLM 없는 단위 테스트 3개 (50줄)
[셀 5-5] run_diagnosis_case(spec, mode, tag) (30줄)  # 9개 인자 → spec 1개
```

---

#### 7. 단원별 즉시 실행 가능한 완화 로드맵

##### 7-1. 비용 대비 효과 순 (Quick Wins → Structural)

| 우선 | 조치 | 대상 | 예상 효과 |
|---|---|---|---|
| ★★★ | `time.sleep(1.5)` → `await asyncio.sleep(1.5)` (4곳) | 06-01 idx11·15, 06-02 idx9, 06-03 idx11 | 04-05 교훈과의 모순 제거 |
| ★★★ | 추적 모드(클라우드/로컬) 출력 1줄 + HTML 주의 박스 | 06-01 idx1 | "대시보드가 비어 있다" 미스터리 제거 |
| ★★★ | `build_candidate` 날짜 판별을 `resolve_target_version` 재사용 | 06-09 idx5, 06-10 idx3 | Unit 05 학습 무효화 신호 제거 |
| ★★★ | PROMPT_SHIP에서 '도서·산간/종이 보냉박스' 제거 → 06-10에서 수리 단계 신설 | 06-09 idx5 L11, 06-10 | 회귀 루프 서사 복원 |
| ★★★ | LLM 의존 assert → `soft_check` + 일치율 | §4-2 목록 | "가짜 실패"로 인한 이탈 방지 |
| ★★☆ | 06-03 `fixed` 프롬프트를 원칙형으로, 고장 주입 라벨링 | 06-03 idx5 L62-101 | 평가 누수 시범 제거 |
| ★★☆ | 클로저 다리 셀(12줄)을 04-06에, 06-08 설명은 "복습"으로 | 04-06, 06-08 | 클로저 미학습 구멍 메움 |
| ★★☆ | 04-05 Semaphore 시각화(8작업×2슬롯) + "gather 실패 예고" 셀 | 04-05 idx15 뒤 | 04-06 절벽 −1.0 |
| ★★☆ | 05-07에 "도구 없는 HITL" 워밍업 + 거절 경로 셀 | 05-07 idx10 앞·idx15 | 05-07 절벽 −1.5 |
| ★★☆ | 06-05 정규식 3단 노출(문자열 화이트리스트 → 미니 문법 → 엔진 import) | 06-05 idx3 | 06-05 절벽 −2.0 |
| ★★☆ | 06-09에서 축약 게이트를 직접 구현 후 `eval_utils`와 일치 확인 | 06-09 | 핵심 개념 체득 |
| ★☆☆ | `crag_lab.py`(Unit 05·06 공용) / `workflow_lab.py`(Unit 04) 모듈화 + 증분 셀 원칙 | 05-09~12, 06-07, 04-02·04·10 | ≥55줄 셀 약 20개 해소, 05-11/12 체감 −2.0 |
| ★☆☆ | 05-11/12 상태에 리듀서 적용(`merge_unique_docs`, `operator.add`) | 05-11 idx8, 05-12 idx6 | 05-03 회수 |
| ★☆☆ | 04-11 앱에 병렬 패턴 추가, 05-13 앱에 `thread_id` 멀티턴 옵션 | apps | 캡스톤 통합성 |
| ★☆☆ | 웹 교재에 미수록 대형 셀 13개 중 06-05·06-07 우선 수록(접이식) | HTML | 예습 경로 단절 해소 |
| ★☆☆ | 05-07을 a/b 2강으로 분할 또는 1일 확장 | 커리큘럼 | 개념 밀도 정상화 |

##### 7-2. 처방 적용 후 예상 난이도 곡선

| 강의 | 현재 | 처방 후(예상) | 핵심 처방 |
|---|---|---|---|
| 04-02 | 5.5 | 4.8 | 워밍업 셀·3분할 |
| 04-06 | 7.5 | 6.3 | 일정 분리·클로저 다리·3분할 |
| 04-08 | 6.5 | 5.8 | `clamp_plan` 재사용·async 변환 diff |
| 04-10 | 6.5 | 5.5 | 이름 유지·점진 노출 |
| 05-07 | 7.5 | 6.0 | 도구 없는 HITL 선행·분할 |
| 05-09 | 6.5 | 5.8 | 진리표 셀 |
| 05-10 | 7.5 | 6.3 | 모듈화·헬퍼 분리 |
| 05-11 | 8.5 | 6.5 | 증분 셀·리듀서·ablation |
| 05-12 | 8.5 | 5.8 | 증분 셀(신규 ~30줄만) |
| 06-01 | 6.5 | 5.8 | 노출 순서·모드 고지 |
| 06-03 | 8.0 | 6.5 | 06-05 선행·순수함수 분리 |
| 06-05 | 8.5 | 6.3 | 정규식 3단 노출·캡슐화 |
| 06-07 | 7.5 | 6.0 | 그래프 import·변경점 표 |
| 06-09 | 7.0 | 6.5 | (난이도는 비슷하나 이해도↑) 축약 게이트 직접 구현 |

→ 처방 후 최대 Δ가 **+1.2 이내**로 수렴하고, 8점대 봉우리가 사라집니다.

---

#### 8. 잘 된 점 (보존 권고)

절벽 진단과 별개로, 다음은 **현재 교재의 강점**이므로 개편 시 반드시 보존해야 합니다.

1. **반례 주도 설계(Counterexample-First)**: 04-02의 `BAD_COUNTEREXAMPLE` 자가 검증, 06-05의 반례 5종, 06-09의 합성 행 게이트 테스트 — "평가기를 평가한다"는 습관을 Unit 04부터 일관되게 심음.
2. **순수 함수 → LLM 순서**: 05-09 `resolve_target_version` 7개 단위 테스트 후 LLM 연결, 04-04 `compute_missing_info` 로컬 assert — 결정론적 부분을 먼저 고정하는 모범.
3. **"모델은 추출, 판단은 Python"** 원칙(04-03/04, 05-09, 04-09 하이브리드 평가자)이 단원을 관통.
4. **실패 동기부여 설계**: 05-08의 실패 3유형(판본 혼입·복합 질문·구어체) → 05-09~12 해결 서사는 탁월. 05-12 → 06 골든셋 연결도 자연스러움.
5. **정직한 결과 보고**: 06-10이 `FINAL_HOLD`를 숨기지 않고 보여 줌, 04-01이 체이닝 비용 증가(2.6배·4.3배)를 그대로 공개.
6. **비유의 질**: 카페 진동벨(04-05), 공용 화이트보드(05-01), 포스트잇(05-03), 게임 세이브(05-07), OMR 채점기(06-05) — 개념 첫 진입을 확실히 도움.
7. **인덱스 페이지의 지도 역할**: `unit-05/index.html` L55-105의 U03/U04/U05 비교표, `unit-06/index.html`의 5대 개념표.

---

#### 부록 A. 계측 원자료 (노트북 코드 셀)

```text
unit-04/01 cells=16 code=8  tot=234 max=66(idx11)   ≥55=[idx11:66]
unit-04/02 cells=14 code=7  tot=307 max=107(idx5)   ≥55=[idx5:107, idx7:86]
unit-04/03 cells=14 code=7  tot=173 max=44(idx5)
unit-04/04 cells=14 code=7  tot=326 max=115(idx3)   ≥55=[idx3:115, idx5:96]
unit-04/05 cells=16 code=8  tot=170 max=50(idx11)
unit-04/06 cells=14 code=7  tot=395 max=114(idx9)   ≥55=[idx3:93, idx9:114, idx11:112]
unit-04/07 cells=14 code=7  tot=172 max=37(idx3)
unit-04/08 cells=14 code=7  tot=231 max=71(idx5)    ≥55=[idx5:71, idx7:55]
unit-04/09 cells=14 code=7  tot=190 max=64(idx5)    ≥55=[idx5:64]
unit-04/10 cells=14 code=7  tot=322 max=191(idx3)   ≥55=[idx3:191, idx5:69]
unit-04/11 cells=12 code=6  tot=254 max=113(idx5)   ≥55=[idx3:78, idx5:113]
unit-05/01 cells=14 code=7  tot=181 max=54(idx7)
unit-05/02 cells=14 code=7  tot=186 max=58(idx11)   ≥55=[idx11:58]
unit-05/03 cells=14 code=7  tot=203 max=53(idx5)
unit-05/04 cells=14 code=7  tot=226 max=91(idx7)    ≥55=[idx3:61, idx7:91]
unit-05/05 cells=14 code=7  tot=259 max=125(idx5)   ≥55=[idx5:125]
unit-05/06 cells=14 code=7  tot=180 max=49(idx3)
unit-05/07 cells=16 code=8  tot=248 max=85(idx11)   ≥55=[idx11:85]
unit-05/08 cells=15 code=7  tot=168 max=50(idx8)
unit-05/09 cells=15 code=7  tot=261 max=68(idx10)   ≥55=[idx6:57, idx8:56, idx10:68]
unit-05/10 cells=15 code=7  tot=382 max=158(idx6)   ≥55=[idx4:75, idx6:158, idx10:58]
unit-05/11 cells=15 code=7  tot=456 max=242(idx8)   ≥55=[idx6:92, idx8:242]
unit-05/12 cells=15 code=7  tot=482 max=270(idx6)   ≥55=[idx4:81, idx6:270, idx8:57]
unit-05/13 cells=13 code=6  tot=128 max=40(idx10)
unit-06/01 cells=16 code=8  tot=278 max=75(idx5)    ≥55=[idx5:75, idx11:56]
unit-06/02 cells=14 code=7  tot=289 max=52(idx5)
unit-06/03 cells=14 code=7  tot=512 max=230(idx5)   ≥55=[idx3:70, idx5:230, idx11:100]
unit-06/04 cells=14 code=7  tot=225 max=75(idx7)    ≥55=[idx7:75]
unit-06/05 cells=16 code=8  tot=435 max=140(idx7)   ≥55=[idx3:111, idx5:59, idx7:140]
unit-06/06 cells=14 code=7  tot=224 max=78(idx7)    ≥55=[idx7:78]
unit-06/07 cells=16 code=8  tot=504 max=274(idx7)   ≥55=[idx1:65, idx7:274]
unit-06/08 cells=14 code=7  tot=232 max=61(idx9)    ≥55=[idx9:61]
unit-06/09 cells=14 code=7  tot=229 max=63(idx5)    ≥55=[idx1:60, idx5:63]
unit-06/10 cells=16 code=8  tot=280 max=71(idx1)    ≥55=[idx1:71, idx3:60]
```

#### 부록 B. 골든셋 키워드 ↔ 프롬프트/동의어 누수 교차표

| 문항 | split | must_include | 등장하는 프롬프트/사전 | 판정 |
|---|---|---|---|---|
| Q03 | dev | 해동, 제외 | 06-03 `fixed`, 06-06 심사관 프롬프트, 06-08/09/10 프롬프트 | dev 튜닝(허용 범위)이나 문항 특정 서술은 과적합 |
| Q04 | dev | 보냉백, 1년 | 06-03 `fixed`("1쪽…2쪽"), 06-09/10 PROMPT_SHIP("1,2쪽") | 정답 위치 하드코딩 |
| Q09 | **holdout** | 20,000원, 15,000원 | 06-05 `KEYWORD_SYNONYMS["20,000원"]` | ⚠️ **holdout 전용 값이 평가기 사전에 존재** |
| Q10 | **holdout** | 밀봉, 제외 | 06-05 동의어 `"밀봉"`, 06-08/09/10 프롬프트 "'밀봉' 개봉 시" | ⚠️ (Q02 질문문에 '밀봉'이 있어 일부 정당화 가능하나 키워드 수준 힌트는 holdout 누수 의심) |
| Q11 | **holdout** | 미지원 | 06-05 동의어(합성 픽스처로 개발했다고 명시), 프롬프트 "'미지원' 항목" | 합성 픽스처 근거 有 — 주석으로 출처 명시 권장 |
| REG01 | regression(06-10) | 도서·산간, 종이 보냉박스 | **06-09** PROMPT_SHIP | ❌ 발견 이전에 해결책 내장(서사 누수) |

---

*감사 방법 메모*: 34개 노트북은 JSON에서 전 셀을 텍스트로 덤프해 정독했고, 37개 HTML은 본문 산문 전체 + 코드 블록 범위/툴팁을 정독(코드 블록은 노트북 셀과 대조). `eval_utils.py`는 함수 목록·세션/폴백(L690-790)·게이트(L1711-1805)·반례 스위트(L2103-2300) 구간을 정독했고 나머지는 시그니처 수준으로 확인. 모든 줄 번호는 2026-11-29 시점 작업 트리 기준입니다.

## 부록 C. OPUS-SHARD-3 원문 (reading-guide · Unit 07~08) — 요약·전환부 진단·곡선·선수지식·API 변동·오개념·코드 벽 46개·시수·로드맵·원자료

### OPUS-SHARD-3 · 난이도 급등(Cognitive Cliff) 정밀 감사 보고서 — Part B1 (`reading-guide` · Unit 07 · Unit 08 · Part A→B 전환)

> **감사 대상**: `web/post-mid/reading-guide.html` + `web/post-mid/unit-07/*.html`(7편) + `web/post-mid/unit-08/*.html`(18편) = **HTML 26편**, `notebooks/unit-07/*.ipynb`(6개) + `notebooks/unit-08/*.ipynb`(17개) = **노트북 23개**, 보조 자산 `src/langchain_lecture/post_mid_db.py` · `apps/unit-08/mcp_care_server.py` · `data/skills/*/SKILL.md`(3종)
> **감사 방식**: 전수 정독(샘플링 없음). 노트북은 JSON 셀 단위로 전체 소스를 추출해 읽었고, HTML은 본문·콜아웃·표·`data-tip` 툴팁과 코드 블록 헤더를 원본 줄 번호와 함께 읽었다. 코드 통계(셀 줄 수·빈 줄·주석·들여쓰기 깊이)와 **개념 최초 등장 위치 색인**은 스크립트로 산출했다(부록 A·B).
> **읽기 전용 준수**: 강의 파일은 하나도 고치지 않았다. 산출물은 이 보고서 하나뿐이다.
> **작성일**: 2026-11-29 · 감사자: Claude Opus 5.5 (OPUS-SHARD-3)

---

#### 0. 표기 규칙과 평가 척도

| 표기 | 의미 |
| :--- | :--- |
| `nb c7` | 노트북 JSON의 **0-based 셀 인덱스** (마크다운 셀 포함). 예: `08-03b nb c11` = 03b 노트북 12번째 셀 |
| `In [N]` / `Cell N` | HTML 코드 블록 헤더에 적힌 라벨. Unit 08은 `In [N]`(코드 셀 순번), Unit 07은 `Cell N`(전체 셀 1-based 번호)을 써서 **두 단원의 라벨 체계가 서로 다르다**(§7-4) |
| `html L123` | 해당 HTML 원본 파일의 줄 번호 |
| `post_mid_db.py:246-259` | 소스 파일 줄 번호 |

**체감 난이도(1.0~10.0) 산정 기준**: 아래 네 축을 합쳐 판단했다. 기준점은 "Part A를 성실히 마친 비전공(과정 A) 수강생이 해당 강의를 시수 안에 혼자 완주할 때 느끼는 부담"이다.

1. **신규 개념 밀도**: 처음 나오는 API·문법·도메인 개념 수 ÷ 배정 시수
2. **코드 구조 부담**: 가장 긴 셀의 줄 수, 들여쓰기 깊이(중첩 `with`/`async with`/클로저), 한 셀에 실험 몇 개가 들어 있는지
3. **선수지식 거리**: 필요한 개념을 마지막으로 배운 시점(며칠 전인지), 아예 배운 적이 없는지
4. **추상화 계층 수**: 한 줄을 이해하는 데 머릿속에 동시에 올려야 하는 실행 계층(예: 이벤트 루프 → 풀 → 커넥션 → 트랜잭션 → 제너레이터) 수

`Δ ≥ +1.5`이거나, Δ는 작아도 **개념의 종류가 바뀌는 질적 전환**(SQL 의미론 → 파이썬 동시성 등)이 있으면 **절벽(Cliff)**으로 판정했다.

---

#### 1. 핵심 요약 (Executive Summary)

##### 1-1. 한 줄 결론

> Unit 07은 **"SQL 첫걸음 → 트랜잭션 → 비동기 풀"을 3일에 압축하면서 생기는 두 번의 절벽(07-03, 07-05→07-06)**만 다듬으면 된다. 반면 Unit 08은 **08-03 → 08-03b 구간에 과정 전체에서 가장 가파른 절벽**이 있다. 4시간짜리 한 강의에 신규 개념 약 24개, 코드 458줄(시간당 114.5줄, Unit 07~08 평균의 약 2.3배)이 몰려 있는데, 그중 6개 이상은 08-11 · 08-14 · 08-15 · Unit 10B에서야 정식으로 가르치는 내용을 미리 당겨 쓴 것이다. 게다가 이 패턴 5종은 **이미 전반부 Unit 04(11개 노트북)에서 배운 내용인데도 03b는 Unit 04를 한 번도 언급하지 않는다.** 이어서 04~16강 중 어느 강의도 03b를 다시 참조하지 않아, 03b는 **앞뒤 연결이 모두 끊긴 고립 강의**가 되었다.

##### 1-2. 절벽 Top 10 (심각도순)

| 순위 | 위치 | 판정 | 한 줄 원인 | 처방 핵심 |
| :---: | :--- | :--- | :--- | :--- |
| 1 | **08-03 → 08-03b** | 🔴 치명 (Δ +2.0, 9.5) | 4h에 `@wrap_model_call`·`request.override`·`asyncio.gather`·`@tool` 서브에이전트·`TodoListMiddleware`·`@after_model(can_jump_to)`·미들웨어 역순 실행 규칙을 한꺼번에 투입. 6개 셀이 모두 65줄 이상 | 2분할 + 재배치(§4-6 옵션 A), 최소한 Unit 04 브리지 + 시수 8h |
| 2 | **07-05 → 07-06** | 🔴 치명 (질적 전환, 8.5) | 동기 SQL에서 `async`/`await`·`create_task`·`nonlocal` 클로저·`AsyncConnectionPool`·**처음 보는 `yield` 제너레이터**를 담은 `@asynccontextmanager`로 한 번에 넘어감. 83줄 셀, 6단 들여쓰기 | `post_mid_db.py:246-259`의 동기 `@contextmanager`를 다리로 먼저 해부한 뒤 비동기판과 나란히 비교 |
| 3 | **08-02 → 08-03** | 🟠 높음 (Δ +2.0, 7.5) | "미들웨어"가 무엇인지 정의도 없이 `ModelFallback`·`ToolRetry`·`@wrap_tool_call(request, handler)`·`ToolCallLimit`·`ModelCallLimit`·`recursion_limit`·`stream_mode`를 한 강의에 투입 | 미들웨어 훅 지도(양파 모델) 1장을 만들고 이후 모든 강의에서 참조 |
| 4 | **08-07 → 08-08** | 🟠 높음 (Δ +1.5, 7.5) | 사용자 식별자 주입 방식 3가지(`RunnableConfig` · 노드 시그니처 `*, store` · `ToolRuntime[Context]`)가 2강에 걸쳐 섞여 나오고, 마지막 절에서 `@dataclass(frozen)`·`@dynamic_prompt`·시맨틱 `InMemoryStore(index=...)`를 한 셀(84줄)에 투입 | 정본 API 1개를 선언하고 비교표 작성, 5절을 별도 강의(08-08b)로 분리 |
| 5 | **07-04 → 07-05** | 🟠 높음 (Δ +1.5, 7.0) | ACID·SAVEPOINT·격리 수준·Dirty Read·Lost Update·`FOR UPDATE`·데드락 등 약 17개 개념. **`FOR UPDATE` 동시성은 실제로 보여 주지 않고 말로만 설명** | `lock_timeout`으로 두 세션의 잠금 대기를 눈으로 보여 주는 실험 추가, 부분 고유 인덱스 위반 실험 추가 |
| 6 | **07-02 → 07-03** | 🟡 중간 (Δ +1.5, 6.5) | JOIN·집계·`ON`과 `WHERE`의 차이·HAVING·CTE 3중 사전 집계를 한 강의에 담음. 행 뻥튀기(Fan-out)는 **나쁜 예 없이 설명만**. HTML에서 핵심 함정 실험이 하나 빠져 있음 | 나쁜 예 쿼리 추가, CTE 360°는 심화로 분리 |
| 7 | **08-10 → 08-11 (5절)** | 🟡 중간 (국소 절벽, 8.0) | `Command(goto, update=runtime.state["messages"]+[...], graph=Command.PARENT)` 상태 조작과 부모·자식 그래프 개념을 한 단락으로만 설명 | 부모·자식 그래프 다이어그램 + "왜 메시지 전체를 넘기는가" 해설 |
| 8 | **08-13 ~ 08-16 (거버넌스 4연타)** | 🟡 중간 (7.5~8.0 고원) | 125줄 · 119줄 · 114줄 · **188줄** 셀. 14 · 15는 각각 4h인데 시간당 코드 81줄 · 88줄. 일부 데모는 실패 장면을 연출해 넣었는데 그 사실을 밝히지 않음(§7-1) | 셀 분할, 데이터 기반 리팩터링, 연출 사실 공개 |
| 9 | **08-05 → 08-06** | 🟡 중간 (Δ +1.5, 7.0) | `trim_messages` 옵션 5개 + 커스텀 요약 그래프 + 내장 미들웨어 2종 + `@wrap_model_call` 관측 훅을 한 87줄 셀에 묶음 | 5절을 2셀로 분할, `"__end__"`와 `END` 혼용 정리 |
| 10 | **Part A → 07-01** | 🟡 중간 (도메인 전환) | 첫 강의부터 아직 배우지 않은 `with conn.transaction()`·`%s` 바인딩·`RETURNING`·`JOIN`·`GROUP BY`·`CASE`를 미리 당겨 씀. 부분 고유 인덱스는 **이름만 확인하고 DDL도 위반 실험도 없음** | 미리 당겨 쓴 문법에 "마법 주문" 표시를 달거나 제거, 부분 고유 인덱스 위반 실험 추가 |

##### 1-3. 구조적 문제 5가지 (개별 절벽보다 근본적인 것)

1. **"미들웨어" 개념 부재**: Unit 08에서 미들웨어 훅 6종(`before_agent`, `before_model`, `wrap_model_call`, `after_model`, `wrap_tool_call`, `after_agent`)과 시그니처 5종이 쓰이는데, **이를 한 장에 정리한 정의나 다이어그램이 단원 어디에도 없다**. 03b html L32의 한 문장이 전부다. 훅 하나가 강의마다 따로 하나씩 처음 등장한다(부록 B).
2. **같은 패턴의 3중 구현이 서로를 참조하지 않음**: Evaluator 루프는 Unit 04-09(전반부) → 08-03b `@after_model` → 08-15 `StateGraph` GEV로 세 번 나온다. 서브에이전트 위임은 08-03b nb c9 → 08-11 nb c7로 두 번 나온다. **강의 사이에 상호 참조가 0건**이다(`grep "03b"` 결과 04~16강 HTML 모두 0건).
3. **사용자 신원(identity) 주입 API의 변동**: 07강 `config["configurable"]["user_id"]` + `InjectedStore`, 08강 노드 시그니처 `(state, config, *, store)`, 08강 5절 `ToolRuntime[Context]` + `context_schema`. 세 방식 중 무엇이 정본이고 언제 무엇을 써야 하는지 **판정표가 없다**.
4. **시수와 밀도의 역배분**: 03b는 4h에 코드 458줄(114.5줄/h)인데, 04강은 8h에 212줄(26.5줄/h), 09강은 8h에 239줄(29.9줄/h)이다. 14 · 15강도 4h에 325줄 · 351줄이다(§9).
5. **연출된 데모와 오개념 위험**: 03b nb c11은 시스템 프롬프트로 "첫 초안은 일부러 빼먹어라"를 지시하고, 15 nb c7은 첫 시도의 불량 초안을 하드코딩하고 평가자 프롬프트에 정답 수치를 미리 넣는다. 09 nb c11의 `Bearer` 토큰은 서버가 검증하지 않는데 툴팁은 "인가된 에이전트만 접근하도록 보호"라고 설명한다. 07-05의 `FOR UPDATE`는 동시성을 실제로 재현하지 않는다(§7).

---

#### 2. Part A → Part B 전환과 `reading-guide.html` 진단

##### 2-1. 전환 지점의 난이도 맥락

- 전반부 마지막 Unit 06(LangSmith · 골든셋 · LLM-as-Judge · Ship/Hold 게이트)의 체감 난이도는 대략 **5.0 수준**의 "평가·운영" 내용이다. 후반부 첫 강의 07-01은 **완전히 새로운 언어(SQL)와 새 실행 환경(Docker PostgreSQL)**으로 넘어간다. 수치상 Δ는 +1.0이지만 **도메인 전환 충격**이 크다.
- `unit-07/index.html` L43-50의 "3가지 위기"(오염 데이터 유입 · 반쪽 변경 · 이벤트 루프 멈춤)는 **왜 SQL을 배워야 하는지를 비전공자 눈높이에서 잘 설득한다**(우수 사례). 다만 세 번째 위기(이벤트 루프)는 07-06까지 5강 동안 다시 등장하지 않는다.

##### 2-2. `reading-guide.html` 선수 체크리스트의 공백

`reading-guide.html` L54-57의 "3분 체크리스트"는 ① `async`/`await`(Unit 04-05), ② `StateGraph` 리듀서·`thread_id`(Unit 05-03 · 07), ③ dev/holdout 분리(Unit 06-04)만 요구한다. 그런데 Unit 07~08 코드를 정독하면 다음 **파이썬 구문 선수지식**이 실제로 필요하고, 이 중 상당수는 Part A에서 거의 또는 전혀 다루지 않았다. Part A 노트북 66개 전수 grep 결과는 다음과 같다.

| 필요한 문법 | 처음 필요한 위치 | Part A(Unit 01~06) 등장 | 판정 |
| :--- | :--- | :--- | :--- |
| `yield` 제너레이터 / `@contextmanager` | 07-06 nb c7 (`@asynccontextmanager`) | **0개 노트북** | 🔴 완전 신규인데 예고 없음 |
| `nonlocal` 클로저 | 07-06 nb c3 | Unit 01 노트북 1개 | 🟠 약 50일 전 1회 |
| `@dataclass`, `field(default_factory)` | 08-08 nb c11, 08-16 nb c1 | Unit 01 노트북 2개 | 🟠 약 60일 전 |
| `asyncio.gather` / `create_task` | 07-06 nb c3, 08-03b nb c7 | Unit 04 노트북 3개 | 🟡 약 45일 전 |
| `async with` | 07-06 전체, 08-09 nb c5 | Unit 04 노트북 1개 | 🟠 사실상 신규 |
| 인자를 받는 데코레이터 (`@after_model(can_jump_to=[...])`) | 08-03b nb c11 | (`@tool` 단순형만) | 🟠 신규 |
| `Generic[T]` 대괄호 타입 (`ToolRuntime[Ctx]`) | 08-08 nb c11 | 0개 | 🟠 신규 |
| Jupyter 최상위 `await` | 07-06 nb c3 | Unit 04 일부 | 🟡 설명 없음 |
| SQL 전반 | 07-01 | Unit 01 · 03 · 06에 `SELECT` 문자열이 일부 있음 | 🟡 사실상 신규 |

**처방 (P1)**: `reading-guide.html` L54 체크리스트 아래에 **"후반부 파이썬 문법 브리지 6종"**(컨텍스트 매니저 프로토콜과 `yield` · 클로저와 `nonlocal`과 늦은 바인딩 · 인자를 받는 데코레이터 · `@dataclass` · `Annotated`/`Literal`/`Generic` 타입 힌트 · Jupyter 최상위 `await`)을 추가하고, 각 항목에 5분짜리 미니 노트북(`notebooks/unit-07/00_python_bridge.ipynb` 신설 제안)을 연결한다. **특히 `yield`는 07-06 진입 전에 반드시 다뤄야 한다.**

##### 2-3. 기타 관찰

- `reading-guide.html` L49 "Docker 상세 원리는 Unit 10에서" 안심 박스는 **전방 참조를 정직하게 밝힌 모범 사례**다. 이 형식을 Unit 08의 전방 참조(§5)에도 똑같이 적용해야 한다.
- `reading-guide.html` L65는 Unit 08을 "① Skill → ② Memory → ③ MCP → ④ Subagent + HITL · 보안 · GEV" 순서로 요약한다. 그런데 **03b(에이전틱 워크플로우 5단계)가 이 흐름의 어디에 속하는지 설명이 없다.** L99 목차 표에만 있다.

---

#### 3. 강의별 난이도 표 (Unit 07~08 · 25편 전수)

> 총 코드 줄수 = 노트북 코드 셀 전체 줄 수(빈 줄·주석 포함). 인덱스 페이지는 HTML 미리보기 코드 블록 기준이다.
> Δ는 직전 강의 대비 차이다. 07-01은 Part A 말미(Unit 06 ≈ 5.0) 대비, 08-01은 07-06 대비.


> *(샤드 3 §3 표 본문 → 본문 §3-7~§3-8 통합 표로 이관)*

##### 3-1. 난이도 곡선 (ASCII)

```
난이도
 10 |                         ██                                              
  9 |                         ██                                              
  8 |               ██     ██ ██                    ██    ██             ██   
  7 |            ██ ██     ██ ██        ██    ██ ██ ██ ██ ██    ██ ██ ██ ██   
  6 |   ██    ██ ██ ██     ██ ██        ██ ██ ██ ██ ██ ██ ██ ██ ██ ██ ██ ██   
  5 |   ██ ██ ██ ██ ██  ██ ██ ██ ██ ██  ██ ██ ██ ██ ██ ██ ██ ██ ██ ██ ██ ██   
    +---------------------------------------------------------------------
     01 02 03 04 05 06 |01 02 03 3b 04 05 06 07 08 09 10 11 12 13 14 15 16
          Unit 07      |                     Unit 08
```

- **Unit 07**: 6.0 → 5.0 → 6.5 → 5.5 → 7.0 → **8.5**. 톱니 모양이지만 끝에서 급격히 치솟는다.
- **Unit 08**: 5.0 → 5.5 → 7.5 → **9.5** → 5.5 → 5.5 → 7.0 → 6.0 → 7.5 → 8.0 → 7.0 → 8.0 → 6.0 → 7.5 → 7.5 → 7.5 → 8.0. **03b에 첨탑 하나**가 솟고, 바로 다음 04강에서 −4.0으로 급락한다. 학습 곡선으로 보면 "중간 보스를 2주 차 월요일에 배치"한 형태다.


> *(샤드 3 §4 4-1~4-11 → 본문 "절벽 해부"로 이관)*

#### 5. 설명되지 않은 선수지식 · 전방 참조 위반 목록

> "전방 참조" = 정식으로 가르치는 강의보다 **먼저** 코드에서 쓰는 것. "미설명" = 어디서도 정식으로 설명하지 않는 것.

| # | 개념 | 처음 쓰는 위치 | 정식으로 가르치는 곳 | 유형 | 심각도 | 처방 |
| :---: | :--- | :--- | :--- | :--- | :---: | :--- |
| 1 | `with conn.transaction():` | 07-01 nb c5 · c7 · c11, 07-04 nb c5 · c7 | 07-05 | 전방 참조(4강 앞) | 🟠 | "🔮 05강 해부" 표시 |
| 2 | `%s` 파라미터 바인딩 · `ANY(%s)` · `(%s OR ...)` 토글 | 07-01 nb c3 · c5, 07-02 nb c5 · c9 | 07-04 | 전방 참조 | 🟡 | 표시 + 07-02 토글 트릭은 실습 셀에서 제거하거나 주석 |
| 3 | `INSERT ... RETURNING` | 07-01 nb c11 | 07-04 nb c5 | 전방 참조 | 🟡 | 표시 |
| 4 | `JOIN` · `GROUP BY` · `CASE` | 07-01 nb c3 | 07-03 | 전방 참조 | 🟡 | 헬퍼로 숨김(§4-1) |
| 5 | 부분 고유 인덱스 동작 | 07-01 표 · 마크다운 | **Unit 11-04**(위반 장면) | 설명만 하고 시연은 7개 단원 뒤 | 🟠 | 07-01 또는 07-05에 위반 실험 |
| 6 | `yield` 제너레이터 / 컨텍스트 매니저 프로토콜 | 07-06 nb c7 | **없음**(Part A 0건) | 미설명 | 🔴 | §4-4 프라이머 |
| 7 | `nonlocal` · 클로저 · `create_task` | 07-06 nb c3 | Unit 01(약 50일 전) / Unit 04 | 원거리 선수지식 | 🟠 | DB 없는 데모 셀 |
| 8 | Jupyter 최상위 `await` | 07-06 nb c3, 03b nb c7, 09 · 10 전체 | 없음 | 미설명 | 🟡 | "노트북은 이미 이벤트 루프 안에서 돈다" 한 줄 |
| 9 | FastAPI `Depends` · `AsyncPostgresSaver` | 07-06 nb c0 · c6 (이름만) | Unit 09 | 전방 참조(이름만) | 🟢 | 현행 유지(이름 언급 수준) |
| 10 | `sanitize_untrusted_data` / 간접 인젝션 | 08-02 nb c5 | 08-14 | 전방 참조 | 🟢 | html L226이 "14강에서 상세 학습"이라고 밝힘(모범) |
| 11 | **"미들웨어" 개념 자체** | 08-03 nb c9 | **없음** | 미설명 | 🔴 | §4-5 훅 지도 |
| 12 | `@wrap_tool_call`의 `(request, handler)` 양파 모델 | 08-03 nb c9 | 없음 | 미설명 | 🟠 | 훅 지도 |
| 13 | `response_format` → `structured_response` | 08-03b nb c3 | 없음(이후 11 · 12에서 재사용) | 미설명 | 🟠 | 03b-1에서 3줄 프라이머 |
| 14 | `@wrap_model_call` · `request.override` | 08-03b nb c5 | 없음(06 · 10에서 관측용으로만) | 미설명 | 🟠 | 훅 지도 ③ |
| 15 | **`@tool`로 감싼 서브에이전트 위임** | **08-03b nb c9** | **08-11** | 전방 참조(8강 앞) | 🔴 | 옵션 A로 재배치 / 역참조 |
| 16 | **`TodoListMiddleware` · `write_todos` · `todos` 상태** | **08-03b nb c9** | **Unit 10B**(Deep Agents) | 전방 참조(다음 단원) | 🔴 | 제거하거나 "10B 예고" 콜아웃 |
| 17 | **`@after_model(can_jump_to)` · `jump_to`** | **08-03b nb c11** | 08-14(`before_agent`로 `jump_to` 재등장) | 전방 참조 | 🔴 | 옵션 A로 15에 편입 |
| 18 | **"after_* 훅은 역순 실행" 규칙** | 08-03b nb c11 주석 · html L649 | 없음 | 미설명 | 🟠 | 훅 지도에 실행 순서 다이어그램 |
| 19 | Evaluator-Optimizer 패턴 | 08-03b nb c11 | 08-15(GEV) · Unit 04-09 | 중복 · 상호 참조 없음 | 🟠 | 역참조 링크 |
| 20 | `asyncio.gather` (에이전트 병렬) | 08-03b nb c7 | Unit 04-05 · 06(약 45일 전) | 원거리 선수지식 | 🟡 | 복습 박스 |
| 21 | SKILL.md의 `execute_refund_ticket` / `create_refund_ticket` | `data/skills/return-policy-check/SKILL.md` 3번 조항 | 존재하지 않는 도구(13강의 HITL 개념만 있음) | 유령 도구 참조 | 🟡 | SKILL.md에 "(13강 HITL 도구 · 이 실습에서는 미구현)" 표기 |
| 22 | `estimate_pickup_fee`(SKILL.md 언급) | `cold-chain-thaw-policy/SKILL.md` | 08-04 인메모리판, 08-09 MCP판(구현이 다름) | 동명이인 구현 2종 | 🟢 | 08-09에서 "04강의 인메모리판이 MCP 서버로 이사" 한 줄 |
| 23 | `@dataclass(frozen=True)` · `Generic[T]` 대괄호 | 08-08 nb c11 | Unit 01 / 없음 | 원거리 · 미설명 | 🟠 | 3줄 프라이머 |
| 24 | 노드 시그니처 주입 `(state, config, *, store)` | 08-08 nb c5 | html L179 한 문장 | 설명 부족 | 🟡 | 키워드 전용 인자 1줄 설명 |
| 25 | `ToolRuntime.state` · `.tool_call_id` | 08-11 nb c11 | 08-08은 `.context` · `.store`만 | 설명 부족 | 🟡 | `ToolRuntime` 속성 표 |
| 26 | `Command` 객체 / 서브그래프를 노드로 | 08-11 nb c11 | 없음 | 미설명 | 🟠 | §4-10 |
| 27 | `Command(resume=...)` | 08-13 nb c5 | Unit 05-07은 `interrupt_before`만 | 신규(설명 있음) | 🟢 | 현행 Tier 지도(html L30-L34)가 좋음 |
| 28 | `@before_agent` · `@after_agent` · `AgentState` | 08-14 nb c9 | 없음 | 미설명(훅 지도 부재) | 🟠 | 훅 지도 ①⑥ |
| 29 | `GenericFakeChatModel` + `bind_tools` 덮어쓰기 | 08-16 nb c1 | Unit 10B-03 | 미설명 · 전방 | 🟠 | §4-11 |
| 30 | `@dataclass` `field(default_factory)` | 08-16 nb c1 | 없음 | 미설명 | 🟡 | 3줄 프라이머 |

---

#### 6. 개념 중복 · API 변동(churn)으로 인한 숨은 인지 비용

| 주제 | 등장 1 | 등장 2 | 등장 3 | 문제 | 처방 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Evaluator 루프 | Unit 04-09 (손코딩) | 08-03b nb c11 (`@after_model` + `jump_to`) | 08-15 nb c7 (`StateGraph` GEV) | 세 구현이 서로 언급하지 않음 | 15강에 "구현 3세대 비교표" |
| 서브에이전트 위임 | 08-03b nb c9 | 08-11 nb c7 | 08-12 nb c3 | 03b가 먼저 쓰고 11은 처음인 것처럼 소개 | 역참조 |
| 사용자 신원 주입 | 07 nb c7 (`config` + `InjectedStore`) | 08 nb c5 (노드 시그니처) | 08 nb c11 (`ToolRuntime` + `context_schema`) | 정본 판정 없음 | §4-8 판정표 |
| `request, handler` 시그니처 | 03 `@wrap_tool_call`(동기) | 03b · 06 `@wrap_model_call`(동기) | 10 `@wrap_model_call`(비동기) + MCP 인터셉터(비동기, 다른 `request` 객체) | 같은 이름, 다른 객체 · 동기/비동기 혼재 | 훅 지도에 "변종" 열 추가 |
| `(state, runtime)` 시그니처 | 03b `@after_model` | 14 `@before_agent` · `@after_agent` | — | 03b와 14 사이 11강 공백 | 훅 지도 |
| 인젝션 정화기 | 08-02 `post_mid_db.sanitize_untrusted_data` | 08-14 nb c3 재구현 `sanitize_untrusted_text` | — | 같은 기능, 이름만 다른 구현 2개 | 14에서 라이브러리 함수 재사용 |
| SKILL.md 파서 | 08-04 nb c3 `parse_skill_file` | 08-05 nb c3 `load_real_skills` 재구현 | — | 복붙 재구현 | 공통 모듈로 이동 |
| 여행 후기 데이터 | 08-11 nb c3 (98줄) | 08-12 nb c3 (구조가 다른 재정의) | — | 비슷하지만 다른 데이터를 다시 읽어야 함 | `data/travel_reviews.json` 공유 |
| `usage_metadata` 합산 | 08-05 nb c7 | 08-10 nb c7 헬퍼 | 08-12에서 인라인 5회 반복 | 같은 식 반복 | `langchain_lecture.sum_input_tokens()` |

**도메인 전환 비용**: Unit 08 17강 안에서 시나리오가 **북카페(01) → 프레시마켓(02) → 도서관(03) → 주말 나들이(03b) → 프레시마켓(04 · 05) → 식단 코치(06~08) → 프레시마켓 MCP(09 · 10) → 제주 · 강릉 여행(11 · 12) → 동아리 · 모임(13~16)**으로 8번 바뀐다. 친숙한 일상 시나리오라는 의도(index html L26)는 좋다. 하지만 **매번 새 데이터 딕셔너리(평균 20~40줄)를 해독해야 하는 외재적 부하**가 생긴다. 특히 03b는 가장 어려운 강의인데도 다른 강의에서 다시 쓰지 않는 새 도메인("나들이")을 들고 온다. 처방(P2): 03b를 08-03과 같은 도서관 도메인으로 통일하거나, 고난도 강의에서는 직전 강의 도메인을 재사용하는 규칙을 둔다.

---

#### 7. 오개념 위험 · 설명과 코드의 불일치 (난이도를 높이는 숨은 요인)

##### 7-1. 실패 장면을 연출해 넣고 밝히지 않은 데모

| 위치 | 연출 방식 | 위험 | 처방 |
| :--- | :--- | :--- | :--- |
| 08-03b nb c11 `evaluator_optimizer_agent` 시스템 프롬프트 | "첫 초안은 조항 코드나 1인 금액 숫자를 생략하고 ..." | 학습자는 "평가기가 실제 LLM 실수를 잡았다"고 믿음. html L642도 "빠지자 ... 반려"라고만 서술 | 연출 사실을 명시하고, 연출 없는 버전을 실습 과제로 |
| 08-15 nb c7 `generator_node` | 첫 시도 불량 초안 하드코딩 | 같은 문제. 첫 시도에는 LLM이 개입하지도 않음 | 명시 + `force_flawed_first` 스위치 |
| 08-15 nb c5 평가자 시스템 프롬프트 | 정답 수치(250000 / 25000)를 미리 주입 | "독립 평가자"의 의미가 퇴색. 평가자 설계의 핵심 교훈(루브릭 일반화)과 반대 | 수치 제거, 회칙만으로 판정 |
| 08-16 대본형 가짜 모델 | 모든 시나리오가 대본 | 의도된 설계(결정론적 테스트)이며 html이 "$0 결정론적 모델"이라고 밝힘 | 현행 유지(모범). 다만 §4-11의 해설 보강 |

##### 7-2. 출력은 맞지만 원리를 잘못 가르치는 실험

| 위치 | 문제 | 처방 |
| :--- | :--- | :--- |
| 07-05 nb c9 | `FOR UPDATE` 효과를 순차 호출로 "증명" → 실제로는 상태 검사 효과 | §4-3 `lock_timeout` 실험 |
| 08-03b nb c5 | `fast_llm`과 `deep_llm`이 같은 모델 → "경량 모델 라우팅으로 비용 절감"이 보이지 않음 | 다른 모델을 쓰거나, 주석으로 "실무에서는 여기를 더 저렴한 모델로" |
| 08-09 nb c11 | 검증하지 않는 Bearer 토큰을 "인가된 에이전트만 접근하도록 보호"라고 설명 | §4-9 |
| 08-14 nb c7 | 전역 `SESSION_GUARD`(08-08 경고와 모순), `write_authorized`가 영원히 False | §4-11 |
| 08-08 nb c11 | 단언이 에이전트 동작이 아니라 Store 직접 호출을 검증 | §4-8 |

##### 7-3. 설명 · 미션과 코드의 불일치

| 위치 | 불일치 | 처방 |
| :--- | :--- | :--- |
| 07-03 nb c10 · html L311 | "WHERE vs HAVING"이라고 하지만 코드는 `ON` 절 | 문구 정정 |
| 07-03 HTML | 노트북의 `Cell 6`(LEFT JOIN 뒤 WHERE 함정)이 HTML 본문에 없음 | 섹션 복원 |
| 07-04 HTML | `sql.Identifier` 화이트리스트 셀(nb c9)이 표에서 "(노트북 Cell 10)"으로만 언급되고 코드 블록이 없음 | 코드 블록 추가 또는 "노트북 전용 심화"로 명시 |
| 08-01 · 08-03 제목 · 표 | "수동 while 루프"인데 코드는 `for ... in range` | "상한 있는 반복 루프"로 통일 |
| 08-03 html L456 | `run_limit` 실습을 지시하지만 실습 셀에 해당 미들웨어가 없음 | §4-5 |
| 08-04 html L325 | 해동 시나리오에서 `get_order_detail`도 실행했다고 서술하지만 단언은 `estimate_pickup_fee`만 확인 | 단언 추가 또는 서술 완화 |
| 08-13 nb c4 · html L224 · L239 | "`wrap_tool_call` 안내문"이라고 하지만 코드에 `wrap_tool_call` 없음 | §4-11 |
| 08-16 html L416 | "reject ... 유일한 PASS"가 성적표와 충돌 | §4-11 |
| 07-06 nb c6 | "Unit 09 `Depends(get_db_conn)`에서 그대로 사용"이라고 하지만 교육용 `lifecycle_log` 인자 때문에 시그니처가 다름 | §4-4 |

##### 7-4. 탐색 마찰

- **셀 라벨 체계 불일치**: Unit 07 HTML은 `Cell N`(마크다운 포함 1-based, 예: 07-01의 첫 코드 셀이 "Cell 2"), Unit 08 HTML은 `In [N]`(코드 셀 순번)을 쓴다. 학습자가 HTML과 노트북을 오갈 때 **같은 단원 묶음(Part B1) 안에서 두 체계를 번갈아 해석해야 한다.** 처방(P2): 하나로 통일한다(`In [N]` 권장 — Jupyter 화면과 일치).

---

#### 8. 벽 같은 코드 셀(Wall-of-Code, ≥ 55줄) 전수 목록과 분할 처방

> 유형: **D** = 데이터 리터럴 위주(읽기 부담은 낮지만 스크롤 피로) · **L** = 로직 위주(인지 부담 높음) · **M** = 혼합. "들여쓰기"는 최대 들여쓰기 단계(4칸 = 1단).
> Unit 07 3개 · Unit 08 43개 = **총 46개 셀**.

| # | 노트북 · 셀 | 줄수 | 유형 | 들여쓰기 | 한 셀에 든 실험 수 | 분할 · 단순화 처방 | 우선순위 |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- | :---: |
| 1 | **08-16 nb c5** | **188** | M | 7 | 4 (Case A~D) | 데이터 기반 `CASES` + `run_case()` 하나로 약 60줄(§4-11) | **P0** |
| 2 | **08-13 nb c7** | **125** | L | 5 | 2 (reject · respond) | 3분할: SQL 도구 / reject 루프 / respond | **P0** |
| 3 | **08-05 nb c3** | **122** | D | 4 | 1 | SOP 9종을 `data/skills_ext/*/SKILL.md` 실제 파일로 이동(04강 파서 재사용) → 약 35줄 | P1 |
| 4 | **08-13 nb c9** | **119** | L | 6 | 2 (1:1 매핑 · when) | 2분할 + `decide()` 헬퍼 | **P0** |
| 5 | **08-15 nb c7** | **114** | L | 5 | 1 (GEV 전체) | (a) 상태 · 노드 3개 정의 (b) 그래프 조립(이름 있는 라우터) (c) 실행 · 출력 | **P0** |
| 6 | 08-11 nb c3 | 98 | D | 2 | 1 | 카탈로그를 `data/travel_reviews.json`으로 이동(12강과 공유) | P1 |
| 7 | 08-14 nb c9 | 95 | L | 4 | 3 (A · B · C) | (a) 훅 2종 (b) 스택 조립 (c) 시나리오 3개 | **P0** |
| 8 | 08-15 nb c3 | 92 | M | 4 | 2 (계약 · 양방향 검증) | (a) `ClubSettlementContract` 정의 (b) `verify_contract` (c) 불량 · 정상 대조 | P1 |
| 9 | 08-10 nb c3 | 90 | D | 3 | 1 | 24개 도구 명세를 JSON으로 이동, 람다 → 팩토리 함수 | P1 |
| 10 | 08-16 nb c7 | 89 | L | 3 | 1 + 단언 7개 | (a) `audit_trajectory_and_ledger` 정의 (b) 성적표 루프 + 단언 | P1 |
| 11 | 08-08 nb c3 | 88 | M | 2 | 1 | 시드 → JSON, 인증 게이트 · 프롬프트 조립기만 남김(약 40줄) | P1 |
| 12 | 08-06 nb c11 | 87 | L | 5 | 2 (Summarization · ContextEditing) | 2분할(§4-7) | P1 |
| 13 | 08-12 nb c3 | 87 | M | 2 | 1 | 데이터 공유화 + 계측 헬퍼를 모듈로 | P2 |
| 14 | **08-03b nb c11** | 85 | L | 3 | 1 (Evaluator) | (a) 평가 함수(순수 파이썬, 미들웨어 없이 단위 테스트) (b) `@after_model` 래핑 + 에이전트 조립 (c) 실행 · 감사 로그. 제너레이터 식 2개를 이름 있는 헬퍼(`current_turn_messages()`, `latest_tool_json()`)로 | **P0** |
| 15 | 08-04 nb c5 | 85 | M | 2 | 1 | `CARE_RECORDS` 데이터를 분리, 도구 3종 정의 셀과 프롬프트 조립 셀로 분할 | P2 |
| 16 | 08-05 nb c5 | 85 | M | 2 | 1 | 04강 주문 데이터 재사용(import), 에이전트 2종 생성만 남김 | P2 |
| 17 | 08-02 nb c5 | 84 | L | 5 | 1 + 단위 점검 2개 | (a) DB 도구 2종 (b) Retriever 도구 (c) 단위 점검 | P1 |
| 18 | 08-08 nb c11 | 84 | L | 2 | 2 (dynamic_prompt · semantic) | 2분할(§4-8) | **P0** |
| 19 | **07-06 nb c7** | 83 | L | **6** | 2 (A · B) | 3분할(§4-4) | **P0** |
| 20 | **08-03b nb c3** | 77 | M | 5 | 1 (Chaining) | (a) `SpotFactSheet` 스키마 (b) 에이전트 2개 (c) 파이프라인 함수 + 대조 실행 | **P0** |
| 21 | 08-14 nb c5 | 76 | M | 3 | 2 (마스킹 · block) | `PIIMiddleware` 4개를 리스트 컴프리헨션으로 압축, block 검증을 별도 셀로 | P1 |
| 22 | **08-03b nb c5** | 75 | L | 3 | 2 (fast · deep) | (a) 프롬프트 · 모델 설정 (b) `@wrap_model_call` 라우터(약 20줄) (c) 실행 · 단언 | **P0** |
| 23 | 08-05 nb c7 | 75 | M | 2 | 1 | 벤치마크 케이스를 데이터로, `measure_run`은 모듈로 | P2 |
| 24 | 08-13 nb c3 | 74 | M | 4 | 2 (read · write 해부) | (a) 파일 도구 3종 (b) HITL 에이전트 + 검증 A (c) 검증 B 해부 | P1 |
| 25 | 08-11 nb c7 | 73 | L | 2 | 1 | (a) Pydantic 2종 (b) 서브에이전트 + 위임 도구 (c) 메인 실행 · 측정 | P1 |
| 26 | 08-03 nb c9 | 73 | L | 3 | 3 (fallback · retry · wrap) | 3분할(§4-5) | **P0** |
| 27 | 08-01 nb c3 | 71 | D | 2 | 1 | 데이터 dict 2개를 별도 셀로, 도구 정의 셀 약 35줄 | P2 |
| 28 | 08-03 nb c5 | 71 | L | 4 | 3 (①②③ 방식) | 방식별 1셀 + 비교 출력 셀 | P1 |
| 29 | **08-03b nb c7** | 71 | L | 3 | 2 (음성 대조 · 벤치) | (a) 전문 에이전트 3개 (b) 검증 헬퍼 + 음성 대조 (c) 순차 vs 병렬 벤치 | **P0** |
| 30 | 08-11 nb c11 | 69 | L | 3 | 1 | (a) 상태 + 핸드오프 도구 (b) 에이전트 2개 + 부모 그래프 (c) 실행 | P1 |
| 31 | 08-14 nb c7 | 69 | L | 3 | 2 (요약 · 강제 우회) | Read · Write 도구 정의 셀과 검증 셀로 분할 + 정상 경로 셀 추가 | P1 |
| 32 | **08-03b nb c9** | 68 | L | 3 | 1 | (a) `delegate_*` 3종 (b) 오케스트레이터(TodoList 제거) (c) 실행 | **P0** |
| 33 | 07-01 nb c3 | 68 | M | 4 | 2 (DDL · 카탈로그) | 2분할(§4-1) | P1 |
| 34 | **08-03b nb c1** | 65 | M | 2 | 0 | import를 사용 셀로 분산, 데이터 · 도구만 남김(약 40줄) | P1 |
| 35 | 08-12 nb c5 | 63 | L | 4 | 1 | 벤치마크 함수와 실행을 분할 | P2 |
| 36 | 08-15 nb c5 | 62 | M | 5 | 1 | 회칙 · 스키마 / 평가 함수 / 실행 | P2 |
| 37 | 08-10 nb c11 | 61 | L | 3 | 1 | 접두어 · 인터셉터 클라이언트 / 셀렉터 에이전트 | P2 |
| 38 | 08-09 nb c11 | 59 | L | 4 | 1 | 인프라를 헬퍼 컨텍스트 매니저로(§4-9) | P1 |
| 39 | 08-01 nb c9 | 58 | M | 5 | 1 | 루프 정의와 비교 실행을 분할 | P2 |
| 40 | 08-06 nb c3 | 58 | D | 3 | 1 | 대화 이력 22개를 JSON으로 | P2 |
| 41 | 08-06 nb c7 | 58 | L | 2 | 1 | 노드 정의와 그래프 조립을 분할 | P2 |
| 42 | 08-09 nb c7 | 57 | M | 2 | 3 (정상 · 미지원 · 보냉백) | 파서 헬퍼를 모듈로, 호출 3건을 각 1셀 | P2 |
| 43 | 08-13 nb c5 | 57 | L | **7** | 2 (approve · edit) | approve / edit 2분할 + `decide()` 헬퍼로 7단 중첩 해소 | P1 |
| 44 | 07-06 nb c3 | 56 | L | 5 | 2 (동기 · 비동기) | 3분할(§4-4) | **P0** |
| 45 | 08-16 nb c1 | 55 | M | 4 | 0 | 장부 클래스 / 가짜 모델 클래스 분리 + 해설 | P1 |
| 46 | 08-16 nb c3 | 55 | L | 5 | 0 | 팩토리 클로저 설명 주석 보강 | P2 |

**관찰**
- **08-03b는 55줄 이상 셀이 6개로 단일 노트북 최다**이고, 6개 모두 P0/P1이다. 03b 전체를 분할하면 셀이 약 18개로 늘어나 4h에는 들어가지 않는다. 이것이 **§4-6에서 옵션 A(2분할)나 B(8h)를 권하는 정량적 근거**다.
- 들여쓰기 6단 이상: 07-06 c7(6), 08-13 c5(7), 08-13 c9(6), 08-16 c5(7). 모두 **중첩 dict 리터럴 또는 중첩 컨텍스트 매니저** 때문이므로 헬퍼 함수로 해소할 수 있다.
- 데이터 위주(D) 셀 7개는 `data/` 폴더로 옮기면 **노트북 로직 가독성이 즉시 개선**된다. 저비용 고효과다.

---

#### 9. 시수 배분 진단과 재배분 제안

| 강의 | 배정 시수 | 코드 줄수 | 줄/h | 신규 개념 | 개념/h | 판정 |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| 07-01 | 4 | 213 | 53.3 | 18 | 4.5 | 과밀(도메인 전환 감안) |
| 07-02 | 4 | 193 | 48.3 | 14 | 3.5 | 적정 |
| 07-03 | 4 | 239 | 59.8 | 13 | 3.3 | 약간 과밀 |
| 07-04 | 4 | 180 | 45.0 | 12 | 3.0 | 적정(여유) |
| 07-05 | 4 | 198 | 49.5 | 17 | 4.3 | 개념 과밀 |
| 07-06 | 4 | 232 | 58.0 | 18 | 4.5 | **과밀 + 질적 전환** |
| 08-01 | 4 | 199 | 49.8 | 10 | 2.5 | 적정 |
| 08-02 | 4 | 213 | 53.3 | 7 | 1.8 | 적정 |
| 08-03 | 4 | 292 | 73.0 | 18 | 4.5 | **과밀** |
| **08-03b** | **4** | **458** | **114.5** | **24** | **6.0** | 🔴 **극도 과밀** |
| 08-04 | 8 | 212 | 26.5 | 8 | 1.0 | 🟦 **과소(여유 과다)** |
| 08-05 | 8 | 332 | 41.5 | 6 | 0.8 | 🟦 **과소** |
| 08-06 | 6 | 284 | 47.3 | 15 | 2.5 | 적정 |
| 08-07 | 5 | 197 | 39.4 | 11 | 2.2 | 적정 |
| 08-08 | 5 | 316 | 63.2 | 17 | 3.4 | 과밀 |
| 08-09 | 8 | 239 | 29.9 | 22 | 2.8 | 개념 많고 코드 적음 → 인프라 해설에 시간 소모 |
| 08-10 | 8 | 284 | 35.5 | 12 | 1.5 | 🟦 여유 |
| 08-11 | 6 | 316 | 52.7 | 14 | 2.3 | 적정(5절 국소 과밀) |
| 08-12 | 6 | 228 | 38.0 | 6 | 1.0 | 🟦 여유 |
| 08-13 | 12 | 501 | 41.8 | 20 | 1.7 | 적정(셀 단위 과밀) |
| 08-14 | **4** | 325 | **81.3** | 14 | 3.5 | 🟠 **과밀** |
| 08-15 | **4** | 351 | **87.8** | 13 | 3.3 | 🟠 **과밀** |
| 08-16 | 8 | 423 | 52.9 | 13 | 1.6 | 적정(셀 단위 과밀) |

**재배분안 (Unit 08 총 104h 유지 · 옵션 A 기준)**

| 조정 | 변경 전 | 변경 후 | 증감 |
| :--- | :---: | :---: | :---: |
| 08-04 Skill 기초 | 8h | 6.5h | −1.5 |
| 08-05 Skill 토큰 | 8h | 6.5h | −1.5 |
| 08-10 MCP 클라이언트 | 8h | 7h | −1 |
| 08-12 토큰 감사 | 6h | 5h | −1 |
| 08-13 HITL | 12h | 11h | −1 |
| **08-03b-1** (미들웨어 지도 + Chaining · Routing) | 4h | 4h | 0 |
| **08-12b** (Parallel · Orchestrator) | — | 3h | +3 |
| 08-14 보안 | 4h | 5h | +1 |
| **08-15** GEV (+ `@after_model` 방식 2) | 4h | 6h | +2 |
| **합계** | | | **0** |

(옵션 B 채택 시: 04 · 05에서 각 2h를 떼어 03b를 8h로 만들면 끝.)

---

#### 10. 우선순위 실행 로드맵

##### P0 — 학습자가 실제로 좌절하는 지점 (이번 개정 주기에 반드시 반영)

| # | 작업 | 대상 | 예상 공수 |
| :---: | :--- | :--- | :---: |
| P0-1 | **08-03b 재설계**(옵션 A/B/C 중 택1) + 연출 공개 + Unit 04 브리지 표 | 03b nb · html, `unit-08/index.html` L177-L181 | A: 1.5일 / B: 0.5일 / C: 0.3일 |
| P0-2 | **미들웨어 훅 지도** 신설 + 각 강의 앵커 | `unit-08/index.html` 또는 03강, 03b · 06 · 08 · 10 · 13 · 14 | 0.5일 |
| P0-3 | **07-06 "뚜껑 열기" 프라이머**(`post_mid_db.py:246-259` → `yield` 순수 예제 → 비동기판 대조) + c3 · c7 분할 | 07-06 nb · html | 0.5일 |
| P0-4 | **07-05 `lock_timeout` 잠금 실험** + 부분 고유 인덱스 위반 실험(07-01 또는 07-05) | 07-01 · 07-05 | 0.3일 |
| P0-5 | **08-09 Bearer 오개념 정정** | 09 nb c11 주석, html 툴팁 | 0.1일 |
| P0-6 | **08-16 nb c5 데이터 기반 리팩터링** + 가짜 모델 해설 | 16 nb · html | 0.5일 |
| P0-7 | **08-13 nb c7 · c9, 08-14 nb c9, 08-15 nb c7 분할** + `decide()` 헬퍼 | 13 · 14 · 15 | 0.7일 |
| P0-8 | **08-03 nb c9 3분할** + 실습 미션 불일치 정정 | 03 | 0.2일 |
| P0-9 | **08-08 신원 주입 판정표** + 5절 분할 + 단언 정정 | 08 | 0.3일 |
| P0-10 | **08-15 연출 공개 · 평가자 정답 누출 제거** | 15 nb c5 · c7 | 0.2일 |

##### P1 — 이해도를 크게 높이는 보강

- `reading-guide.html` L54에 "후반부 파이썬 문법 브리지 6종" + `00_python_bridge.ipynb`(§2-2)
- 07-01 미리 당겨 쓴 문법에 "🔮" 표시 · nb c3 분할
- 07-03 Fan-out 나쁜 예 · 실습 문구 정정 · HTML `Cell 6` 복원
- 08-06 nb c11 분할, 08-11 부모 · 자식 그래프 다이어그램과 "왜 메시지를 통째로" 해설
- 08-14 `SESSION_GUARD` 경고 + 정상 송금 경로 시연
- 데이터 위주 셀 7개의 `data/` 이동(05 c3, 10 c3, 11 c3, 08 c3, 06 c3 등)
- 역참조 링크 일괄 삽입(11 → 03b ④, 14 → 03b ⑤, 15 → 03b ⑤ · Unit 04-09)

##### P2 — 마감 품질

- 셀 라벨 체계 통일(`In [N]`), "while 루프" 용어 통일, 08-16 html L416 문구, 08-04 html L325 서술과 단언 일치
- 중복 구현 통합(정화기 · SKILL 파서 · `usage_metadata` 합산 → `langchain_lecture` 모듈)
- 03b 도메인을 직전 강의(도서관)와 통일하는 방안 검토
- SKILL.md의 유령 도구(`execute_refund_ticket` · `create_refund_ticket`) 표기

---

#### 11. 잘된 점 (유지해야 할 설계 자산)

비판 위주의 감사이지만, 개정할 때 **훼손하면 안 되는 강점**을 명시한다.

1. **문제 → 사고 재현 → 해법 → 단언의 4단 서사**: 07-05 nb c3 vs c5(반쪽 변경 vs 자동 롤백), 08-01 nb c7(짝 누락 400 에러), 08-06 nb c3(고아 ToolMessage), 08-16 Case B(궤적은 통과하는데 장부는 실패). 모두 "왜 필요한지"를 **에러 메시지로 체감**하게 하는 탁월한 설계다.
2. **"💡 개념 먼저 잡기" 비유 박스**: 전화 회선 vs 창구 직원(07-01), 양식지 칸(07-04), 책상 위 작업 공간(08-00), 백과사전 vs 목차(08-04). 비전공자 진입 장벽을 실질적으로 낮춘다.
3. **🔍 출력 결과 읽기 + ⚠️ 초보자 단골 실수 + 🧪 실습 미션의 3박자**가 26편 전체에서 일관된다.
4. **assert 기반 자기 검증 노트북**: 출력 수치가 바뀌면 바로 깨지므로 교재 품질 회귀를 막는 장치로도 훌륭하다.
5. **전방 참조를 정직하게 밝힌 사례**: `reading-guide.html` L49(Docker → Unit 10), 08-02 html L226(인젝션 → 14강), 08-13 html L30-L34(HITL Tier 1 → 2 → 3 진화 지도). **이 형식을 §5의 미표시 전방 참조 전체로 확장하는 것이 가장 비용 대비 효과가 큰 개선**이다.
6. **03b html L30-L34의 설계 기준**("단일 루프 제어는 미들웨어, 독립 계약 · 동시성 · 격리는 다중 `create_agent` 조합")은 실무 아키텍처 판단 기준으로 매우 가치 있다. 위치와 분량만 고치면 Unit 08의 대표 강의가 될 수 있다.

---

#### 부록 A. 노트북 코드 통계 원자료

| 노트북 | 셀 수 | 코드 셀 | 최대 셀(인덱스:줄) | 총 코드 줄 | ≥55줄 셀 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| 07-01 | 12 | 6 | c3:68 | 213 | c3 |
| 07-02 | 10 | 5 | c3:51 | 193 | — |
| 07-03 | 12 | 6 | c7:49 | 239 | — |
| 07-04 | 12 | 6 | c7:50 | 180 | — |
| 07-05 | 12 | 6 | c9:43 | 198 | — |
| 07-06 | 10 | 5 | c7:83 | 232 | c3, c7 |
| 08-01 | 12 | 6 | c3:71 | 199 | c3, c9 |
| 08-02 | 12 | 6 | c5:84 | 213 | c5 |
| 08-03 | 14 | 7 | c9:73 | 292 | c5, c9 |
| 08-03b | 14 | 7 | c11:85 | **458** | c1, c3, c5, c7, c9, c11 |
| 08-04 | 12 | 6 | c5:85 | 212 | c5 |
| 08-05 | 12 | 6 | c3:122 | 332 | c3, c5, c7 |
| 08-06 | 14 | 7 | c11:87 | 284 | c3, c7, c11 |
| 08-07 | 12 | 6 | c7:51 | 197 | — |
| 08-08 | 14 | 7 | c3:88 | 316 | c3, c11 |
| 08-09 | 14 | 7 | c11:59 | 239 | c7, c11 |
| 08-10 | 14 | 7 | c3:90 | 284 | c3, c11 |
| 08-11 | 14 | 7 | c3:98 | 316 | c3, c7, c11 |
| 08-12 | 12 | 6 | c3:87 | 228 | c3, c5 |
| 08-13 | 14 | 7 | c7:125 | **501** | c3, c5, c7, c9 |
| 08-14 | 12 | 6 | c9:95 | 325 | c5, c7, c9 |
| 08-15 | 12 | 6 | c7:114 | 351 | c3, c5, c7 |
| 08-16 | 12 | 6 | c5:**188** | 423 | c1, c3, c5, c7 |
| **합계** | | | | **Unit 07: 1,255 / Unit 08: 5,170** | **46셀** |

#### 부록 B. 핵심 개념 최초 등장 색인 (노트북 코드 셀 기준, grep 산출)

| 개념 | 등장 위치(노트북-셀) | 비고 |
| :--- | :--- | :--- |
| `asynccontextmanager` · `nonlocal` | 07-06 c1 · c3 | Part A의 `yield` 0건 |
| `asyncio.gather` | 07-06 c3 → 08-03b c7 | |
| `wrap_tool_call` | 08-03 c9 → 08-13 c5(주석만) | |
| `ModelFallback` · `ToolRetry` · `ToolCallLimit` · `ModelCallLimit` | 08-03 c9 · c11 → 08-03b c1 | |
| `wrap_model_call` / `request.override` | **08-03b c1 · c5** → 08-06 c11 · 08-10 c11 | override는 03b 단 1회 |
| `after_model` | **08-03b만** | 이후 재등장 없음 |
| `TodoListMiddleware` / `write_todos` | **08-03b만** | Unit 10B 개념 |
| `response_format` / `structured_response` | **08-03b c3** → 08-11 c7 · 08-12 c3 | |
| `jump_to` | **08-03b c11** → 08-14 c9 | |
| `before_model` | **미사용** | 03b html L32에 이름만 언급 |
| `before_agent` · `after_agent` · `AgentState` | 08-14 | |
| `trim_messages` / `RemoveMessage` / `SummarizationMiddleware` | 08-06 | |
| `InMemoryStore` / `InjectedStore` / `Annotated` | 08-07 → 08-08 | |
| `ToolRuntime` / `context_schema` / `dynamic_prompt` / `index=` | 08-08 c11 → 08-11 c11(`ToolRuntime`) | |
| `@dataclass` | 08-08 c11, 08-16 c1 | Part A Unit 01만 |
| `FastMCP` / `stdio_client` / `ClientSession` / `MultiServerMCPClient` | 08-09 → 08-10 | |
| `LLMToolSelectorMiddleware` | 08-10 c11 | |
| `Command(` / `Command.PARENT` | 08-11 c11 → 08-13 · 14 · 16 | Part A 0건 |
| `interrupt(` / `HumanInTheLoopMiddleware` | 08-13 → 08-14 · 16 | |
| `PIIMiddleware` | 08-14 | |
| `model_validator` | 08-15 | |
| `GenericFakeChatModel` | 08-16 | `BaseChatModel` 직접 상속은 없음 |

---

*본 보고서는 읽기 전용 감사 결과물이다. 강의 파일(`web/` · `notebooks/` · `src/` · `data/` · `apps/` · `tests/` · `scripts/` · `docs/curriculum.md`)은 하나도 수정하지 않았다.*

## 부록 D. OPUS-SHARD-4 원문 (Unit 09~12 + 10B) — 요약·곡선·선수지식·코드 벽 54개·횡단 처방·실행 계획·브리지 예제·React 체크리스트

### OPUS-SHARD-4 · 난이도 절벽(Difficulty-Cliff) 심층 감사 보고서 — `Unit 09 ~ Unit 12` (+ `Unit 10B`)

> **감사 범위**: `web/post-mid/unit-09 · unit-10 · unit-10b · unit-11 · unit-12` HTML 45페이지(본강 40 + 인덱스 5) 전수, `notebooks/unit-09 · 10 · 10b · 11` 28개 노트북 전 코드 셀(HTML에 노출되지 않은 숨김 셀 포함), `apps/unit-09/care_agent_api.py`(1,413줄) · `apps/unit-09/static/index.html`(353줄), `deploy/unit-10/*`, `tests/test_care_service_smoke.py`(557줄), `scripts/run_deploy_gate.py`(547줄), `apps/daypilot/` 백엔드·프론트엔드·하네스 전 파일.
> **원칙**: 코스 파일은 읽기 전용. 이 문서가 유일한 산출물입니다.
> **감사자 관점**: 비전공 포함 부트캠프 수강생(Unit 01~08 이수 직후)이 "혼자 노트북을 열었을 때" 실제로 막히는 지점.

---

#### 0. 방법론 · 지표 정의

| 지표 | 정의 |
|---|---|
| **체감 난이도 (1.0~10.0)** | 신규 개념 수, 개념 간 결합도(동시에 머리에 올려야 하는 개념 수), 최대 셀 길이, 선수지식 미설명 구간 수, "실행만 하고 이해는 못 하는" 블랙박스 비중을 종합한 감사자 판정. 5.0 = Unit 08 평균 수준, 7.5 이상 = 다수 학생이 보조 없이 완주 불가, 9.0 이상 = 강사 라이브 해설 없이는 사실상 이탈. |
| **Δ (점프폭)** | **시간순 직전 강의** 대비 차이. Unit 12 `01~04`는 43일차(Unit 06 직후)에 배치되므로 직전은 `Unit 06-10`(타 샤드, 추정치), Unit 12 `05`는 86일차이므로 직전은 `Unit 11-08`. 인덱스 페이지의 Δ는 직전 단원 마지막 강의 대비. |
| **최대 / 총 코드 줄수** | HTML 본문 `<pre>` 코드 블록 기준(출력 블록 제외). 노트북에만 있고 HTML에 노출되지 않은 **숨김 셀**이 더 크면 `(nb 숨김 N)`으로 병기. `code-hl` 팝오버형 인라인 발췌(예: 09-04의 `_build_care_agent` 발췌, 09-08의 JS 발췌)는 집계에서 제외됨. |
| **신규 등장 개념 수** | 해당 강의에서 처음 등장하거나, 이전에 이름만 언급되고 이번에 처음 실제 코드로 쓰이는 API·문법·운영 개념의 수(감사자 카운트). |
| **셀 표기** | `HTML-L###` = HTML 파일 실제 줄 번호, `nb[i]` = `.ipynb` JSON의 0-기반 셀 인덱스(코드/마크다운 통합 인덱스). HTML 캡션의 "Cell N" 표기와 다를 수 있음. |

선수지식 노출 여부는 `web/pre-mid/*`, `web/post-mid/unit-07~08`, `notebooks/unit-01~08` 전체를 grep으로 교차 확인했습니다(예: `@app.` 0건, `uvicorn` 0건, `pytest` 0건, `addEventListener` 0건, `React` 0건, `Dockerfile` 0건, `OpenTelemetry` 0건, `yield` 0건(전반부), `BaseChatModel` 웹 페이지 0건).

---

#### 1. 핵심 요약 (Executive Summary)

##### 1.1 한 줄 결론
Part B2(Unit 09~11)는 **"검증 결과는 화려하지만, 학생이 같은 코드를 처음부터 다시 쓸 수 있게 만드는 다리(bridge)가 빠진"** 구조입니다. 거의 모든 강의가 *이미 완성된 1,000줄대 레퍼런스 앱을 `ASGITransport`/`subprocess`/Python 파서로 찔러 보고 `assert`가 통과하는 것을 관찰*하는 형식이어서, 체감 난이도는 "읽기"보다 "재현"에서 폭발합니다. Unit 12는 43일차 브리지에 가이드 장치(🌱)를 일부 두었지만 불충분하고, 87일차 `12-12`는 **JS를 한 줄도 직접 써 본 적 없는 학생**을 React 19 + TypeScript + Tailwind로 곧장 던집니다.

##### 1.2 Top 12 난이도 절벽 (심각도 순)

| 순위 | 위치 | 절벽 유형 | Δ | 한 줄 진단 |
|---|---|---|---|---|
| 1 | **10-04** 백업·복원 드릴 | 개념 폭탄 + 159줄 단일 셀 | **+4.0** | "백업 강의"인데 인지부하의 60%가 커스텀 `BaseChatModel` 서브클래싱·`FOR UPDATE`·바이너리 `COPY`·시퀀스 동기화 |
| 2 | **11-01** E2E Trace · OTel | 단원 경계 급등 + 100/114줄 셀 + 숨김 헬퍼 | **+4.0** | 덕타이핑 가짜 LangSmith 클라이언트 + OTel SDK 3종 세트를 개념 설명 없이 조립 |
| 3 | **11-04** 승인 순서·DB 부작용 감사 | **199줄** 단일 셀(샤드 최대) | **+3.0** | 세 번째로 재발명되는 결정론 채팅 모델 + 핵심 방어인 부분 고유 인덱스 DDL은 화면에 없음 |
| 4 | **09-06 → 09-07 → 09-08** 프론트엔드 | 숨은 부채 → 폭발 | **+3.0** (06→07) | "HTML·CSS·JavaScript 기초" 강의에 JS 코드 **0줄**, 07강에서 바이트 단위 UTF-8 증분 디코딩, 08강에서 139줄 숨김 Python 드라이버 |
| 5 | **12-12** React 19 + TS + Tailwind | 미학습 스택 직행 | +1.0 (실질 **+4.0**) | 5행짜리 "5분 입문 사전"이 전부. "Unit 09에서 `getElementById`까지 배웠더라도"라는 전제 자체가 사실과 다름(U09 HTML 내 0회) |
| 6 | **09-03 → 09-04** FastAPI 첫 만남 | 프레임워크 + 테스트 하네스 동시 도입 | +1.5 / +1.0 | Hello-World 라우트 없이 `lifespan`·`ASGITransport`·`asyncio.gather`로 시작, 04강은 "SSE 강의"인데 SSE를 **만드는** 코드(`yield`, `StreamingResponse`)가 0회 |
| 7 | **10B-02 / 10B-03** Deep Agents | 시간 대비 밀도 최대 | +1.5 / 0 | 2시간 강의(10B-03)에 129줄·102줄 셀, 신규 API 약 15종 → 시간당 약 190줄 |
| 8 | **10-07** pytest 스모크 스위트 (8시간) | 기술 이전(Skill-transfer) 실패 | +0.5 | pytest 강의인데 `def test_`·`@pytest.mark.asyncio`·fixture가 Unit 10 HTML 전체에서 **0회**. AST로 함수명만 읽고 `subprocess`로 실행 |
| 9 | **Unit 12 `01~04` @ 43일차** | 선수지식 역전 | ≈0 (용어 밀도 급증) | 43일차 팀(Streamlit+Chroma)에게 REST/SSE/401·403·409/Docker/TS 예시로 EARS를 가르치고, 템플릿은 **아직 배우지 않은 `pytest`** 를 필수 검증 명령으로 요구 |
| 10 | **12-11** DayPilot 백엔드 | U09에 없던 FastAPI 관용구 대량 등장 | +2.0 | `@app.exception_handler`, `CORSMiddleware`, `Annotated[..., Depends()]` 타입 별칭, `psycopg.sql.Identifier` + f-string 이중 중괄호 |
| 11 | **11-08** 회귀 루프 | 직전 강의(11-07, 가장 쉬움) 대비 급등 | +2.5 | 103줄 `run_v2_repaired_service`가 11-02의 132줄 로직을 거의 복제 → 반복이지만 "다시 읽어야 하는" 벽 |
| 12 | **10-06** EC2 배포 | 제목과 내용 불일치 | +1.5 | EC2 생성·SSH·키페어·apt 설치·Nginx `sites-available` 절차 부재, 대신 저자 로컬 경로(`/Users/mhso/.docker/bin/docker`)가 하드코딩된 60줄 셀 |

##### 1.3 반복적으로 관찰된 8대 구조적 결함 (Systemic Patterns)

1. **"생산자 코드 부재" 패턴** — 소비(테스트·호출)는 보여 주고 생산(구현)은 숨김. 09-04(SSE 생산자 0회), 10-07(테스트 함수 0회), 11-04(부분 고유 인덱스 DDL 0회), 11-01/02/05/07(핵심 헬퍼가 숨김 셀).
2. **"시뮬레이션 세금(Simulation Tax)"** — Unit 10 전체가 Docker/Compose/GitHub Actions를 실제 실행 대신 **Python 파서·감사기**로 가르침. `.dockerignore` fnmatch 엔진(76줄), SHA-256 연쇄 캐시 시뮬레이터(57줄) 등 *학습 목표보다 어려운 메타 코드*를 읽어야 함. 정작 `Dockerfile`(26줄)·`docker-compose.yml`(41줄)·워크플로 YAML(59줄) **원문은 한 번도 통째로 보여 주지 않음**(10-02 HTML `FROM python` 0회, 10-08 `runs-on` 0회).
3. **숨김 노트북 셀** — HTML에 보이지 않는데 HTML 코드가 의존하는 정의: 09-02 `nb[1]` 105줄, 09-08 `nb[5]` 139줄, 11-01 `nb[6]` 93줄, 11-02 `nb[4]` 83줄, 11-05 `nb[6]` 121줄, 11-07 `nb[4]` 61줄 — **합계 602줄**이 웹 교재에서 보이지 않음.
4. **가짜 모델 난립(Fake Model Sprawl)** — 결정론 채팅 모델을 4번 각각 다르게 구현: `DeterministicCareChatModel`(앱, 약 350줄), `DeterministicBackupDrillModel`(10-04), `FakeChatModelWithTools(GenericFakeChatModel)`(10B-03, 5줄), `DeterministicAuditChatModel`(11-04). `BaseChatModel` 서브클래싱은 정식으로 가르친 적이 없고, 가장 쉬운 방식(10B-03)이 가장 늦게 나옴.
5. **JS를 쓰지 않는 프론트엔드 교육** — 09-06(JS 0줄) → 09-07(JS는 Python이 출력한 발췌로만) → 09-08(JS 발췌 2조각 + Python 미러 드라이버). 학생은 **브라우저 콘솔에 JS 한 줄도 쳐 보지 않은 채** Unit 09를 마치고, 87일차에 React+TS로 직행.
6. **pytest를 쓰지 않는 테스트 교육** — fixture가 웹 교재에 처음 등장하는 곳은 **86일차 `12-05`**. 그 전까지 학생은 pytest를 `subprocess.run([... "-m", "pytest"])`로만 접함.
7. **43일차 가드의 부분 적용** — 🌱 안내 박스가 인덱스·02·03·04에는 있으나 **`12-01`에는 없음**. 03·04의 "43일차 즉시 치환 템플릿"은 훌륭하지만 템플릿 자체가 미학습 `pytest`를 요구.
8. **교재 내부 모순** — ① `09-09` "프레임워크 학습 자체를 목표로 삼지 말고 353줄 바닐라 재사용·UI 15% 이내" vs `12-12` React+TS+Tailwind 1,295줄 프론트엔드, ② `12-12` "Unit 09에서 `document.getElementById`까지 배웠더라도"(U09 HTML 0회), ③ `11-08` 최종 체크리스트 "멀티스테이지 Dockerfile"(U10-02는 단일 스테이지), ④ U09 인덱스 "로컬 PostgreSQL 16 컨테이너"(Docker는 U10에서 처음 학습).

---

#### 2. 강의별 난이도 표 (45페이지 전수)

> ★ = Δ ≥ +1.5 또는 고밀도 과부하(절벽 후보), ☆ = 숨은 부채(쉬워 보이나 다음 강의 절벽의 원인)


> *(샤드 4 §2.1~2.5 표 → 본문 §3-9~§3-13 통합 표로 이관)*

##### 2.6 난이도 곡선 시각화 (시간순)

```
난이도
 9.0 |                 ■10-04                         ■11-04
 8.5 |       ■09-04                ■10B-02 ■10B-03 ■11-01                            ■12-12
 7.5 |    ■09-03  ■09-07 ■09-08                          ■11-02   ■11-08        ■12-09  ■12-11
 7.0 |                          ■10-07    ■10B-01             ■11-05
 6.5 |                       ■10-06                       ■11-06       ■12-05 ■12-06
 6.0 |  ■09-02 ■09-05        ■10-02 ■10-08                ■11-03          ■12-08
 5.5 |■09-01                                                              ■12-07 ■12-10
 5.0 |            ■10-01 ■10-03 ■10-05                       ■11-07   [12-04@43일차]
 4.5 |        ■09-06                                                  [12-01,12-03@43일차]
 4.0 |              ■09-09                                            [12-02@43일차]
     +----69----72----75----78----80----82----84----86----87 (일차)
```

곡선이 **톱니형(saw-tooth)** 이며, 하강 직후 급상승하는 패턴(09-06→09-07, 10-03→10-04, 11-00→11-01, 11-07→11-08)이 4회 반복됩니다. 하강 구간이 "다음 절벽을 위한 준비 없이 그냥 쉬운" 형태라는 것이 핵심 문제입니다.


> *(샤드 4 §3 3.1~3.18 → 본문 "절벽 해부"로 이관)*

#### 4. 미설명 선수지식 인벤토리 (Unexplained Prerequisites)

> **첫 사용 위치** = 학생이 처음 코드로 마주치는 곳, **설명 상태** = 그 시점에 해설이 있었는가.

##### 4.1 Python 언어 기능

| 구문 | 첫 사용 위치 | 설명 상태 | 비고 |
|---|---|---|---|
| 제너레이터 `yield` | U07-06 `get_db_conn`(전반부 0회) → 09-03 `lifespan` | ✗ 제너레이터 자체 미설명 | SSE 생산자(비동기 제너레이터)의 기반 |
| 비동기 제너레이터 `async def ...: yield` | 09-07 L244 `sse_gen` (앱 L1255) | ✗ | 09-04에서 먼저 필요 |
| 데코레이터 작성·스택 | 09-03 `@demo_app.get`, 앱 L1184–1186 3중 데코레이터 | △ (전반부 1페이지) | 동일 함수에 라우트 데코레이터 3개 중첩 |
| Jupyter 최상위 `await` | 09-03 L94 | ✗ | 일반 `.py`에선 `asyncio.run` 필요하다는 점 미언급 |
| `importlib.util.spec_from_file_location` | 09-03 nb[1] | ✗ (10-06 주석 1줄) | 6회 복붙 |
| 괄호 다중 `with (...)` (3.10+) | 09-02 L156, 앱 L1135 | ✗ | |
| 덕 타이핑(프로토콜) | 11-01 `client=trace_collector`, 11-07 `CanaryTelemetrySink` | ✗ | |
| `copy.deepcopy` vs 얕은 복사 | 11-01 | ○ 비유 설명 | U01-05 복습 연결 권장 |
| `StrEnum`, `zoneinfo.ZoneInfo` | 12-05 L277 | △ 주석 1줄 | 과정 첫 등장 |
| f-string 리터럴 중괄호 `{{}}` | 12-11 L100 | ✗ | `sql.SQL.format`과 결합 |
| 코드 속 문자열 코드(삼중 따옴표 소스) | 10B-02 L48 | ✗ | 3중 층위 |
| `lambda req: req.tool_call[...]` 콜백 | 10B-03 L393 | ✗ | `InterruptOnConfig(when=)` |

##### 4.2 FastAPI / HTTP

| 개념 | 첫 사용 | 설명 상태 |
|---|---|---|
| 라우트 데코레이터 `@app.get/post`, 경로·바디 파라미터 | 09-00 미리보기, 09-03 L94 | ✗ (Hello World 부재) |
| `uvicorn` 실행·`--reload`·`--host 0.0.0.0` | 09-08 L335 미션, 10-01 표 | △ (10-01에서 바인딩만) |
| Swagger `/docs`, OpenAPI | 12-07 각주 | ✗ (U09에서 한 번도 안 엶) |
| HTTP 상태코드 체계(2xx/4xx/5xx), 422 구조(`loc`/`type`) | 09-03 | △ 결과 해석만 |
| `Depends`, `Header(alias=...)` | 09-00 코드, 09-05 표 | ✗ 정의 코드 미노출 |
| `StreamingResponse`, `media_type="text/event-stream"` | 09-07 L244 (09-04에서 필요) | ✗ 순서 역전 |
| `app.state`, `lifespan` | 09-03 | ○ 은행 비유 |
| `httpx.ASGITransport`, `AsyncClient(base_url=...)`, `client.stream`, `aiter_lines`/`aiter_raw` | 09-03, 09-04, 09-07 | △ |
| `@app.exception_handler`, `CORSMiddleware`, `Annotated[..., Depends]` | 12-11 L227 | ✗ U09에 없던 관용구 |
| `StaticFiles`/`FileResponse` 정적 서빙 | 앱 L1157/1181 (09-08) | ✗ |

##### 4.3 PostgreSQL

| 개념 | 첫 사용 | 설명 상태 |
|---|---|---|
| `CREATE INDEX ... USING hnsw (... vector_cosine_ops)` | 09-01 L144 | ○ 돋보기 박스 |
| `search_path` URI `options=-c ...` | 09-02 nb[1] 숨김 | ✗ (09-04 pitfall 1줄) |
| `SELECT ... FOR UPDATE` | 앱 L859 (09-04), 10-04 L47 | △ U07 2페이지 언급, 실행 관찰 없음 |
| `pg_try_advisory_lock(hashtext(%s))` / `pg_advisory_unlock` | 앱 L1329/1364 (09-04) | ✗ 산문 2회 |
| `INSERT ... ON CONFLICT DO NOTHING` | 앱 L675 (09-05) | ✗ |
| `INSERT/UPDATE ... RETURNING` | 10-04 L47, 12-02 Case 09 | ✗ |
| `REPEATABLE READ READ ONLY`, 바이너리 `COPY TO/FROM STDIN` | 10-04 L318/L460 | △ 주석 |
| `TRUNCATE ... RESTART IDENTITY`, `setval(pg_get_serial_sequence)` | 10-04 L460 | ○ 표 |
| `pg_dump -Fc` / `pg_restore --clean --single-transaction` | 10-04 (문자열 출력만) | ✗ 미실행 |
| 부분 고유 인덱스(`CREATE UNIQUE INDEX ... WHERE`) | 11-04 (헬퍼 내부, `post_mid_db.py:99`) | ✗ DDL 미노출 |
| `psycopg.errors.UniqueViolation`, `exc.diag.constraint_name` | 11-04 L529 | △ |
| `psycopg.sql.Identifier`, `= ANY(%s)`, JSONB, UUID | 12-11 L100 | △ 주석 |
| `information_schema.columns` | 12-08 L138 | ○ |

##### 4.4 JavaScript / TypeScript / React / Node

| 개념 | 첫 사용 | 설명 상태 |
|---|---|---|
| `const`/`let`, 화살표 함수, 템플릿 리터럴, 구조분해 | 09-07 L80 출력 발췌 | ✗ |
| `fetch`, `resp.ok`, `resp.json().catch(...)` | 09-07, 09-09 | △ |
| `ReadableStream.getReader()`, `TextDecoder({stream:true})` | 09-07 | ○ (Python 미러로) |
| `addEventListener`, `DOMContentLoaded`, `textContent`, `Object.freeze` | 09-06(산문)/09-08 발췌 | △ 실행 경험 0 |
| `async function`, `Promise`, `.then/.catch`, `Promise.all` | 12-12 L187 | ✗ |
| JSX, 컴포넌트=함수, props | 12-12 L187 | △ (props 0회) |
| `useState`, `useEffect`, `useRef`, `key` 리마운트, `AbortController` | 12-12 L42 표 | △ 5행 |
| TS `interface`, 유니온 타입, 제네릭 `<T>`, `as`, `?`, `??`, `public readonly` | 12-12 L123 | △ 주석 일부 |
| `import.meta.env`, Vite 개발 서버, CORS | 12-12 L123 / L34 | △ |
| Node.js·`npx`·`npm install`·`node_modules` | 12-07 L113 괄호 주석 | ✗ 설치 단계 전무 |
| Tailwind 유틸리티 클래스 | 12-12 표 | △ |
| `tsc --noEmit`, `strict: true` | 12-00 용어집, 12-03 각주 | ○ |

##### 4.5 Linux / Docker / Nginx / AWS / CI

| 개념 | 첫 사용 | 설명 상태 |
|---|---|---|
| Docker 컨테이너 자체(PG16 `127.0.0.1:15432`) | **09-00 L203** (Docker 학습 전) | ✗ 순서 역전 |
| 쉘 기초(`cd`/`ls`/파이프/`sudo`/`&&`) | 10-01 이후 전제 | ✗ 단원 없음 |
| Dockerfile 지시어 원문 | 10-02 (파서 출력만) | △ |
| `docker build`/`docker compose up` 실제 출력 | — | ✗ 미실행 |
| SSH 접속·키페어·EC2 인스턴스 생성 | 10-05 pitfall(`ssh -L`), 10-06 | ✗ |
| Nginx `sites-available`/`systemctl` | 10-06 런북 표 | △ 명령만 |
| GitHub Actions YAML(`on`/`jobs`/`needs`/`if`/`services`) | 10-08 | △ 감사기로만 |
| `$GITHUB_STEP_SUMMARY` | 11-06 L353 | ○ |

##### 4.6 테스트 / 관측성 / LangChain 내부

| 개념 | 첫 사용 | 설명 상태 |
|---|---|---|
| pytest `def test_` + `assert` 수집 규칙 | 10B-02 문자열 / 12-05 | ✗ (U10-07에 없음) |
| pytest fixture(`yield`, `autouse`, 이름 주입) | **12-05 L206** | △ 주석 1줄 |
| `@pytest.mark.asyncio`, `conftest.py` | 12-06 L274 (fixture 정의 미노출) | ✗ |
| `parametrize`, `-rs --strict-markers` | 12-06 (언급) | ✗ |
| `BaseChatModel` 서브클래싱(`_generate`/`bind_tools`/`model_copy`/`ChatResult`) | **10-04 L47** | ✗ (이후 11-04 재등장) |
| `GenericFakeChatModel` | 10B-03 L327 | ○ (가장 쉬운데 가장 늦음) |
| `astream(stream_mode=[...])` 튜플·`tool_call_chunks` | 앱 L1261 (09-04) | ✗ pitfall 1줄 |
| LangSmith run tree·`create_run` 시점·`process_inputs` | 11-01 | ○ 등기우편 비유 우수 |
| OpenTelemetry Provider/Processor/Exporter | 11-01 L558 | ✗ 개념 그림 없음 |
| `configure_trace_policy` 전역 상태 | 11-01 L558 | △ |
| AgentEvals 4모드 | 11-03 | ○ 우수 |
| "뮤테이션 테스트" 용어 | 11-06(개념만) → 12-10 돋보기 | △ 이름 뒤늦게 |

---

#### 5. 코드 벽(Wall-of-Code) 셀 전수 목록 (≥ 55줄)

> 구분: **H** = HTML 노출, **숨김** = 노트북에만 존재(HTML 미노출). 분해안은 "셀 수 → 각 셀 책임".

| # | 강의 | 위치 | 줄수 | 구분 | 내용 | 분해안 |
|---|---|---|---|---|---|---|
| 1 | 09-01 | HTML-L144 / nb[5] | 59 | H | DDL + HNSW + executemany + pg_indexes | 3셀: DDL·인덱스 / 적재 / 카탈로그 확인 |
| 2 | 09-02 | nb[1] | **105** | 숨김 | 임포트·빈 스키마 DROP/CREATE·URI·도구 2종·모델·프롬프트·팩토리 | 4셀 + HTML 승격: 스키마·URI / 도구 2종 / 팩토리 / 상수 |
| 3 | 09-04 | HTML-L240 / nb[5] | 57 | H | 1차 인스턴스 정지 + 끼워넣기 409 + DB 무변경 + 2차 복원 | 3셀: 정지·409 / DB 무변경 / 재시작 복원 |
| 4 | 09-04 | HTML-L307 / nb[7] | **107** | H | edit 400 / 동시 2회 / notice edit / reject / 원장 검증 | 4셀(시나리오별) + 공용 `post_resume()` 헬퍼 |
| 5 | 09-05 | HTML-L121 / nb[5] | 73 | H | 401 / 403 열람 / 403 가로채기 / 200 승인 | 2셀: 거부 3종 / 정당 승인·보존 확인 |
| 6 | 09-07 | HTML-L244 / nb[7] | 75 | H | `mini_sse_app` 3라우트 + 19바이트 분절 수신 | 2셀: 서버 정의(→09-04로 일부 이동) / 수신·복원 |
| 7 | 09-08 | nb[5] | **139** | 숨김 | `CareWebConsoleDriver` | HTML 승격 + 메서드별 4셀 + JS 대응표 |
| 8 | 09-08 | HTML-L125 / nb[7] | 73 | H | 전송→F5 복원→403 유지→더블클릭 | 3셀: 전송·DB / F5·403 / 더블클릭·커밋 |
| 9 | 09-08 | HTML-L238 / nb[9] | 77 | H | JS 정적 계약 + notice edit + 409 보존 + reject | 3셀: 정적 계약 / edit / 409·404·reject |
| 10 | 10-02 | HTML-L136 / nb[5] | 57 | H | SHA-256 연쇄 캐시 시뮬레이터 | 실제 `docker build` 2회로 대체, 시뮬레이터는 선택 심화 |
| 11 | 10-02 | HTML-L321 / nb[9] | 76 | H | `.dockerignore` 파서·fnmatch·합성 트리·용량 모델 | 삭제 권고 → `docker build` 컨텍스트 크기 비교 5줄 |
| 12 | 10-04 | HTML-L47 / nb[1] | **159** | H | 임포트 + URI + 가짜 모델 + 에이전트 팩토리 + 시드 + HITL | 5셀 + 가짜 모델·팩토리를 공용 헬퍼로 |
| 13 | 10-04 | HTML-L222 / nb[3] | 82 | H | 8테이블 명세 + 재귀 지문 함수 | 2셀: 테이블 명세(데이터) / 지문 함수(30줄) |
| 14 | 10-05 | HTML-L241 / nb[7] | 62 | H | Budgets JSON + 감사기 | 2셀: JSON 데이터 / 감사 함수 |
| 15 | 10-06 | HTML-L290 / nb[9] | 60 | H | compose config 실측 + 롤백 시뮬레이션 (개인 경로 하드코딩) | 2셀 + L293 하드코딩 제거 |
| 16 | 10-07 | HTML-L213 / nb[5] | 90 | H | HITL 정지·끼워넣기·재시작·가로채기·edit·6중 동시 | 3셀 + "같은 내용을 `def test_`로 쓰면" 대조 셀 |
| 17 | 10B-01 | HTML-L133 / nb[3] | 60 | H | 격리 폴더 + 120건 픽스처 생성 + tiktoken | 2셀: 픽스처(→데이터 파일) / 토큰 비교 |
| 18 | 10B-01 | HTML-L291 / nb[7] | 55 | H | Store 적재 + CompositeBackend + 에이전트 + 3검증 | 2셀: 백엔드 조립 / 실행·검증 |
| 19 | 10B-02 | HTML-L48 / nb[1] | **112** | H | 소스·테스트 문자열 + AGENTS/SKILL 작성 + 초기 pytest | 소스·테스트를 실제 파일로 분리 → 3셀 |
| 20 | 10B-02 | HTML-L173 / nb[3] | 83 | H | 클린룸 평가기 + @tool + SubAgent + CompiledSubAgent | 3셀: 클린룸 / SubAgent / CompiledSubAgent |
| 21 | 10B-02 | HTML-L269 / nb[5] | 60 | H | 코딩 하네스 실행 + 궤적·diff 검증 | 2셀: 실행 / 검증 |
| 22 | 10B-03 | HTML-L44 / nb[1] | **129** | H | 임포트 + 하네스 + reject/edit/approve + 중복 차단 | 4셀: 준비 / reject / edit / approve·중복 |
| 23 | 10B-03 | HTML-L393 / nb[9] | **102** | H | 조건부 HITL A/B + 상태 주입 + 결정 트리 | 4셀(주제별) |
| 24 | 11-01 | HTML-L92 / nb[2] | **100** | H | 재귀 마스킹 + 훅 + 수집기 클래스 + 준비 | 3셀 |
| 25 | 11-01 | HTML-L203 / nb[4] | 63 | H | 매니페스트 생성·검증 | 2셀: 생성 / 검증 |
| 26 | 11-01 | nb[6] | 93 | 숨김 | 하위 `@traceable` 함수 3종 | HTML 승격, 함수별 3셀 |
| 27 | 11-01 | HTML-L305 / nb[8] | **114** | H | 사후 마스킹 반례 + 정석 엔드포인트 + 실행 | 3셀: 반례 / 엔드포인트 정의 / 실행 |
| 28 | 11-01 | HTML-L558 / nb[14] | 63 | H | OTel 파이프라인 + TracePolicy + 에이전트 + 검증 | 3셀: OTel 3단 / 정책·실행 / 속성 검증 |
| 29 | 11-02 | nb[4] | 83 | 숨김 | `TEMPORAL_EVAL_CASES` + 진단기 | 데이터 카드로 HTML 승격 |
| 30 | 11-02 | HTML-L141 / nb[6] | 69 | H | 3분리 진단기 + 합성 반례 | 2셀 |
| 31 | 11-02 | HTML-L226 / nb[8] | **132** | H | 구조화 스키마 + 프롬프트 2종 + 라우터 + 3모드 RAG + 단언 | 5셀: 스키마·프롬프트 / 라우터 / 검색 / 생성·인용 / T02 실행 |
| 32 | 11-03 | HTML-L82 / nb[2] | 56 | H | 시그니처 + 도구 4종 | 2셀 |
| 33 | 11-03 | HTML-L151 / nb[4] | 74 | H | 4모드 평가기 + 궤적 빌더 + 5시나리오 행렬 | 3셀 |
| 34 | 11-04 | HTML-L46 / nb[2] | 86 | H | 2스키마 초기화 + 인덱스 조회 + 스냅샷 헬퍼 | 3셀 + 부분 인덱스 DDL 게재 |
| 35 | 11-04 | HTML-L146 / nb[4] | **199** | H | 기준 궤적 + 가짜 모델 + 3변형 팩토리 + 러너 | 4셀(§3.12) |
| 36 | 11-04 | HTML-L443 / nb[10] | 75 | H | 교차 감사기(3불변식) + 4시나리오 | 2셀: 감사기 / 실행 |
| 37 | 11-05 | HTML-L53 / nb[2] | **110** | H | SKILL 로더 + **SOP 9종 데이터** + 토큰 비교 | SOP를 JSON으로 → 25줄 |
| 38 | 11-05 | nb[6] | **121** | 숨김 | 15개 도구 + load_skill + 워크로드 | 데이터 카드 + 도구 목록 표로 승격 |
| 39 | 11-05 | HTML-L237 / nb[8] | 83 | H | 통제 정책 + 도구 필터 + 변형 러너(클로저) | 3셀 |
| 40 | 11-05 | HTML-L397 / nb[12] | 60 | H | 파레토 선별 게이트 | 2셀 |
| 41 | 11-06 | HTML-L170 / nb[6] | 55 | H | 9종 반례 스위트 | 표 + 루프 2셀 |
| 42 | 11-06 | HTML-L268 / nb[8] | 69 | H | CLI 래퍼 + 변이 파일 + 4회 실행 | 3셀: 래퍼 / 변이 생성 / 실행·표 |
| 43 | 11-07 | HTML-L42 / nb[2] | 58 | H | 텔레메트리 싱크 + 카나리 턴 + 피드백 | 2셀 |
| 44 | 11-07 | nb[4] | 61 | 숨김 | 윈도 로그 생성기·백분위·집계 | 데이터 카드 승격 |
| 45 | 11-07 | HTML-L144 / nb[8] | 61 | H | 카나리 윈도 판정기 | 2셀: 롤백 규칙 / 조사 규칙 |
| 46 | 11-08 | HTML-L90 / nb[4] | 70 | H | 장애 원문 + 헬퍼 2종 + 취약 버전 | 3셀 |
| 47 | 11-08 | HTML-L185 / nb[6] | 83 | H | 비식별화 + Dev/REG/Holdout 데이터 + 해시 | 데이터 → JSON, 코드 20줄 |
| 48 | 11-08 | HTML-L279 / nb[8] | **103** | H | 수리 버전 서비스(11-02 중복) | 11-02 공용 함수 재사용 + diff만 |
| 49 | 12-05 | HTML-L277 | 67 | H | `models.py` 발췌 | 2블록: Enum·검증기 / DTO |
| 50 | 12-06 | HTML-L94 | 61 | H | RED 테스트 | 2블록: 헬퍼·충돌 / 마감·임계치 |
| 51 | 12-06 | HTML-L170 | 61 | H | `scheduler.py` | 함수별 3블록 |
| 52 | 12-08 | HTML-L138 | 59 | H | FastMCP 인스펙터 | 도구별 3블록 |
| 53 | 12-11 | HTML-L100 | 55 | H | `repository.py` 발췌 | 2블록: `create_task` / `resolve_confirmation` |
| 54 | 12-12 | HTML-L123 | 56 | H | `client.ts` 발췌 | 2블록: `requestJson<T>` / `streamDailyBriefing` |

**집계**: ≥55줄 셀 **54개**(HTML 노출 48 · 숨김 6). ≥100줄 셀 **13개**(09-02 숨김 105, 09-04 107, 09-08 숨김 139, 10-04 159, 10B-02 112, 10B-03 129·102, 11-01 100·114, 11-02 132, 11-04 199, 11-05 110·숨김 121, 11-08 103). 경계값(53~54줄): 09-02 L156(53), 09-04 L167(54)·L432(54), 10-05 L56(54), 11-06·11-04 등 — 분할 시 함께 정리 권장.

---

#### 6. 단원 횡단 처방 (Cross-cutting Prescriptions)

##### 6.1 "생산자 먼저, 소비자 나중" 순서 원칙
- 09-04에 SSE 생산자 12줄(§3.2), 10-07에 테스트 함수 작성(§3.8), 11-04에 인덱스 DDL(§3.12), 11-01/02/05/07 숨김 셀 승격(§3.10~3.11).

##### 6.2 "실행 우선, 시뮬레이션은 심화" 원칙 (Unit 10)
- 모든 설정 파일 원문 정독 → 실제 1회 실행 → (선택) Python 시뮬레이터. Docker 미설치 학생을 위한 스킵 가드: `if shutil.which("docker") is None: print("Docker 미설치 — 아래 출력 예시를 보세요")`.

##### 6.3 숨김 셀 제로 정책
- HTML이 참조하는 모든 이름(`TEMPORAL_EVAL_CASES`, `fetch_order_from_db`, `ALL_15_TOOLS`, `logs_by_window`, `CareWebConsoleDriver`, `build_hitl_agent`)은 최소한 접이식 `<details>`로라도 HTML에 존재해야 함. 노트북 빌드 시 "HTML 미노출 셀이 HTML에서 참조되는가"를 검사하는 스크립트를 `scripts/`에 두는 것을 권장(현재 감사에서 602줄 검출).

##### 6.4 가짜 모델 통합 (`langchain_lecture.fakes`)
- 제안 모듈: `ScriptedChatModel(GenericFakeChatModel)` (10B-03 방식, `bind_tools` → `self`) + 규칙 기반 `RuleChatModel(rules: list[Callable[[messages], AIMessage|None]])`.
- 도입 순서: **10B-03 이전에 쓰는 10-04에서 처음 1회 설명**하고, 11-04·앱은 같은 모듈을 import. 그러면 10-04 L47(159줄)·11-04 L146(199줄)이 각각 약 60~70줄씩 감소.

##### 6.5 LLM 비결정성 단언 정책
- 실제 LLM 셀(10B-01/02/03, 11-02/03/05/08)의 `assert`를 `soft_check()`(실패 시 경고 + 결정론 대역 결과로 진행)로 바꾸고, 하드 `assert`는 결정론 모델 셀에만.

##### 6.6 시간 배정 재조정
| 강의 | 현행 | 권장 | 근거 |
|---|---|---|---|
| 10B-03 | 2h | 3h(10B-01을 2.5h로 축소) | 시간당 코드 약 190줄 |
| 10-04 | 6h | 6h 유지, 가짜 모델 제거로 실습 여유 확보 | |
| 10-07 | 8h | 8h 중 2h를 "pytest 작성 랩"으로 전환 | 반복 시나리오 축소 |
| 09-06 | 5h | 5h 중 2h를 실제 JS 랩으로 | §3.4 |
| 12-12 | 2h | 2h + 사전 과제(Node 설치·`npm run dev`) | §3.18 |

##### 6.7 교재 내부 모순 정리 목록 (수정 권고)
1. `web/post-mid/unit-09/09-frontend-scope-and-project-boilerplate-guide.html:319` ↔ `unit-12/12-...:9,44` — 프론트엔드 전략 메시지 통일(§3.18 선택지 명시).
2. `unit-12/12-...:44` — "`getElementById`까지 배웠더라도" 전제 정정.
3. `unit-11/08-...:581` — "멀티스테이지 `Dockerfile`" → "`uv.lock` 잠금·비루트 `Dockerfile`".
4. `unit-09/index.html:203` — "로컬 PostgreSQL 16 컨테이너"에 "(Docker 사용법은 Unit 10에서 학습, 지금은 `docker compose -f deploy/unit-10/docker-compose.yml up -d db` 한 줄만 실행)" 각주.
5. `unit-10/06-...:293` — 저자 개인 경로 하드코딩 제거.
6. `unit-11/08-...` 최종 체크리스트 "Unit 07~08: 부분 고유 인덱스" → 실제 노출 위치(11-04 + `post_mid_db.py`)로 정정.

---

#### 7. 우선순위 실행 계획

| 우선순위 | 조치 | 대상 | 예상 공수 | 기대 효과(Δ 완화) |
|---|---|---|---|---|
| **P0** | 09-06에 실제 JS 랩 + 07강 앞 JS 문법 카드 10장 | 09-06/07, 12-12 | 1일 | 09-06→07 Δ +3.0 → +1.5, 12-12 실질 Δ +4.0 → +2.0 |
| **P0** | 09-03 FastAPI 0→1 브리지 + 09-04 SSE 생산자 12줄 + 107줄 셀 4분할 | 09-03/04 | 1일 | 09-04 체감 8.5 → 7.5 |
| **P0** | 10-04 가짜 모델·팩토리 헬퍼화 + 159줄 셀 5분할 + `pg_dump` 실물 경로 | 10-04 | 1일 | Δ +4.0 → +2.0 |
| **P0** | 11-04 199줄 셀 4분할 + 부분 고유 인덱스 DDL 게재 | 11-04 | 0.5일 | Δ +3.0 → +1.5 |
| **P0** | 12-01 🌱 가드 추가 + 12-04 EARS 43일차 예시 탭 + 12-02 자가진단 43일차판 | 12-01/02/04 | 0.5일 | 43일차 이탈 위험 감소 |
| **P1** | 10-07 pytest 3단계 다리 + `conftest.py` 전문 게재 | 10-07, 12-05/06 | 1일 | 12-05/06 fixture 충격 완화 |
| **P1** | 숨김 셀 6개 HTML 승격(602줄) + 검사 스크립트 | 09-02/08, 11-01/02/05/07 | 1일 | 블랙박스 제거 |
| **P1** | 11-01 덕타이핑 박스 + OTel 3단 그림 + 100/114줄 분할 | 11-01 | 0.5일 | Δ +4.0 → +2.5 |
| **P1** | `care_agent_api.py` 읽기 지도 표 + Lite 판 | 09-03~09 | 1일 | Unit 09 전체 체감 −0.5 |
| **P1** | 12-12 React 읽기 가이드(환경 박스 + 10행 사전 + `BulkConfirmModal` 정독) | 12-12 | 0.5일 | 체감 8.5 → 7.0 |
| **P2** | Unit 10 설정 파일 원문 정독 + 실제 실행 셀 + 시뮬레이터 강등 | 10-02/03/08 | 1.5일 | 시뮬레이션 세금 제거 |
| **P2** | 10B-02 소스·테스트 문자열 → 실제 파일, 10B-03 3h 확대·L393 분할 | 10B-02/03 | 1일 | 밀도 완화 |
| **P2** | `langchain_lecture.fakes` 통합 + LLM soft-check 정책 | 10-04, 10B-03, 11-04, 앱 | 1일 | 재현성·중복 제거 |
| **P2** | 11-02/11-08 RAG 서비스 공용화 + 11-08 diff 제시 | 11-02/08 | 0.5일 | 11-08 Δ +2.5 → +1.0 |
| **P2** | 10-06 EC2 0→배포 12단계 체크리스트 | 10-06 | 0.5일 | 실전 배포 막힘 해소 |
| **P2** | 12-09 단일 에이전트 기준 서술 + 정규식 표 / 12-11 관용구 대응표 | 12-09/11 | 0.5일 | Δ +1.5/+2.0 → +0.5/+1.0 |

---

#### 부록 A. 43일차 선수지식 가드 표준 문안 (12-01 및 기타 43일차 페이지용)

```html
<div class="callout callout-primer">
  <div class="callout-title">🌱 43일차(중간 프로젝트) 선독 안내 — 오늘 몰라도 되는 것 / 꼭 가져갈 것</div>
  <p><strong>몰라도 되는 것</strong>: <code>@app.post</code>(Unit 09 웹 서버), SQL·PostgreSQL(Unit 07),
     <code>401/403/409</code>(Unit 09), Docker·pytest(Unit 10), React·TypeScript(Unit 12-12)</p>
  <p><strong>오늘 가져갈 것</strong>: ① 한 줄 프롬프트가 왜 위험한가(70% 문제),
     ② 우리 팀 <code>AGENTS.md</code> 4섹션, ③ 슬라이스마다 커밋 + 3-Strike Rollback</p>
  <p><strong>우리 팀 검증 명령</strong>: pytest 대신 <code>uv run python scripts/smoke_rag.py</code>
     (assert 3줄)로 시작하고, Unit 10 이후 pytest로 교체하세요.</p>
</div>
```

#### 부록 B. 브리지 미니 예제 모음 (각 15줄 이내)

1. **FastAPI 0→1** — §3.1 코드 (라우트·경로 파라미터·Pydantic·`/docs`에서 422 관찰)
2. **SSE 생산자** — §3.2 코드 (`async def gen(): yield ...` + `StreamingResponse`)
3. **JS DOM 랩** — §3.4 코드 (버튼 → 불변 갱신 → `textContent`)
4. **pytest 3단계** — §3.8 코드 (순수 함수 → fixture → async)
5. **OTel 3단** (11-01 앞):
   ```python
   from opentelemetry.sdk.trace import TracerProvider
   from opentelemetry.sdk.trace.export import SimpleSpanProcessor
   from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
   exporter = InMemorySpanExporter()                  # ③ 어디로 보낼까 (메모리 / 사내 OTLP)
   provider = TracerProvider()                        # ① 스팬을 만드는 공장
   provider.add_span_processor(SimpleSpanProcessor(exporter))  # ② 만들자마자 바로 넘김
   with provider.get_tracer("demo").start_as_current_span("db_lookup") as span:
       span.set_attribute("gen_ai.request.model", "gpt-4o-mini")
   print([s.name for s in exporter.get_finished_spans()])   # ['db_lookup']
   ```
6. **가짜 채팅 모델 최소형** (10-04 앞):
   ```python
   from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
   class ScriptedChatModel(GenericFakeChatModel):
       def bind_tools(self, tools, **kw): return self   # 도구 목록은 무시하고 대본대로만 답함
   model = ScriptedChatModel(messages=iter([AIMessage(content="", tool_calls=[...]), AIMessage(content="완료")]))
   ```

#### 부록 C. `12-12` React 읽기 체크리스트 (학생 배포용)

| 보이는 코드 | Python으로 읽으면 | 확인 질문 |
|---|---|---|
| `export function App() { ... return (<div>...</div>) }` | 화면을 반환하는 함수 | 이 함수가 반환하는 최상위 태그는? |
| `<DailyBriefingDrawer open={briefingOpen} userId={currentUser} />` | `DailyBriefingDrawer(open=..., user_id=...)` 호출 | 넘기는 인자(props)는 몇 개? |
| `const [tasks, setTasks] = useState<TaskRead[]>([])` | `st.session_state.tasks = []` + 갱신 함수 | `setTasks`를 부르면 무슨 일이? |
| `useEffect(() => { ...; return () => controller.abort(); }, [currentUser])` | "currentUser가 바뀔 때마다 실행, 바뀌기 직전엔 정리" | 정리 함수가 막는 버그는? |
| `requestJson<T>(...): Promise<T>` | `def request_json(...) -> T` (제네릭) | `listTasks`의 T는? |
| `errBody.detail ?? \`HTTP ${status}\`` | `err.get("detail") or f"HTTP {status}"` | `??`와 `or`의 차이(빈 문자열)? |
| `className="flex gap-2 rounded-xl"` | CSS 클래스 조합 | 버튼 색을 바꾸려면 어느 단어? |

---

##### 감사 메모
- 본 보고서의 줄 번호는 2026-11-29 시점 저장소 상태 기준입니다. HTML 줄 번호는 `<pre>` 시작 줄, 노트북 셀은 0-기반 JSON 인덱스입니다.
- `Unit 08-16`·`Unit 06-10`의 난이도는 타 샤드 범위로 추정치(각각 약 6.0·5.0)를 Δ 산정에만 사용했습니다.
- 코스 파일은 일절 수정하지 않았습니다.
## 부록 E. 132개 노트북 ≥60줄 셀 계측 원자료 (2026-11-29 · 이 종합본 기준)

| 순위 | 셀 | 줄 |
|---:|---|---:|
| 1 | `06-07 nb c7` (셀8) | 274 |
| 2 | `05-12 nb c6` (셀7) | 270 |
| 3 | `05-11 nb c8` (셀9) | 242 |
| 4 | `06-03 nb c5` (셀6) | 230 |
| 5 | `11-04 nb c4` (셀5) | 199 |
| 6 | `04-10 nb c3` (셀4) | 191 |
| 7 | `08-16 nb c5` (셀6) | 188 |
| 8 | `10-04 nb c1` (셀2) | 159 |
| 9 | `05-10 nb c6` (셀7) | 158 |
| 10 | `06-05 nb c7` (셀8) | 140 |
| 11 | `09-08 nb c5` (셀6) | 139 |
| 12 | `11-02 nb c8` (셀9) | 132 |
| 13 | `10B-03 nb c1` (셀2) | 129 |
| 14 | `05-05 nb c5` (셀6) | 125 |
| 15 | `08-13 nb c7` (셀8) | 125 |
| 16 | `08-05 nb c3` (셀4) | 122 |
| 17 | `11-05 nb c6` (셀7) | 121 |
| 18 | `08-13 nb c9` (셀10) | 119 |
| 19 | `04-04 nb c3` (셀4) | 115 |
| 20 | `04-06 nb c9` (셀10) | 114 |
| 21 | `08-15 nb c7` (셀8) | 114 |
| 22 | `11-01 nb c8` (셀9) | 114 |
| 23 | `04-11 nb c5` (셀6) | 113 |
| 24 | `04-06 nb c11` (셀12) | 112 |
| 25 | `10B-02 nb c1` (셀2) | 112 |
| 26 | `06-05 nb c3` (셀4) | 111 |
| 27 | `11-05 nb c2` (셀3) | 110 |
| 28 | `04-02 nb c5` (셀6) | 107 |
| 29 | `09-04 nb c7` (셀8) | 107 |
| 30 | `09-02 nb c1` (셀2) | 105 |
| 31 | `11-08 nb c8` (셀9) | 103 |
| 32 | `10B-03 nb c9` (셀10) | 102 |
| 33 | `06-03 nb c11` (셀12) | 100 |
| 34 | `11-01 nb c2` (셀3) | 100 |
| 35 | `08-11 nb c3` (셀4) | 98 |
| 36 | `04-04 nb c5` (셀6) | 96 |
| 37 | `08-14 nb c9` (셀10) | 95 |
| 38 | `04-06 nb c3` (셀4) | 93 |
| 39 | `11-01 nb c6` (셀7) | 93 |
| 40 | `05-11 nb c6` (셀7) | 92 |
| 41 | `08-15 nb c3` (셀4) | 92 |
| 42 | `05-04 nb c7` (셀8) | 91 |
| 43 | `08-10 nb c3` (셀4) | 90 |
| 44 | `10-07 nb c5` (셀6) | 90 |
| 45 | `03-13c nb c11` (셀12) | 89 |
| 46 | `08-16 nb c7` (셀8) | 89 |
| 47 | `08-08 nb c3` (셀4) | 88 |
| 48 | `08-06 nb c11` (셀12) | 87 |
| 49 | `08-12 nb c3` (셀4) | 87 |
| 50 | `04-02 nb c7` (셀8) | 86 |
| 51 | `11-04 nb c2` (셀3) | 86 |
| 52 | `05-07 nb c11` (셀12) | 85 |
| 53 | `08-03b nb c11` (셀12) | 85 |
| 54 | `08-04 nb c5` (셀6) | 85 |
| 55 | `08-05 nb c5` (셀6) | 85 |
| 56 | `03-14b nb c7` (셀8) | 84 |
| 57 | `03-15 nb c9` (셀10) | 84 |
| 58 | `08-02 nb c5` (셀6) | 84 |
| 59 | `08-08 nb c11` (셀12) | 84 |
| 60 | `07-06 nb c7` (셀8) | 83 |
| 61 | `10B-02 nb c3` (셀4) | 83 |
| 62 | `11-02 nb c4` (셀5) | 83 |
| 63 | `11-05 nb c8` (셀9) | 83 |
| 64 | `11-08 nb c6` (셀7) | 83 |
| 65 | `10-04 nb c3` (셀4) | 82 |
| 66 | `03-13b nb c9` (셀10) | 81 |
| 67 | `05-12 nb c4` (셀5) | 81 |
| 68 | `03-14b nb c5` (셀6) | 80 |
| 69 | `04-11 nb c3` (셀4) | 78 |
| 70 | `06-06 nb c7` (셀8) | 78 |
| 71 | `08-03b nb c3` (셀4) | 77 |
| 72 | `09-08 nb c9` (셀10) | 77 |
| 73 | `08-14 nb c5` (셀6) | 76 |
| 74 | `10-02 nb c9` (셀10) | 76 |
| 75 | `05-10 nb c4` (셀5) | 75 |
| 76 | `06-01 nb c5` (셀6) | 75 |
| 77 | `06-04 nb c7` (셀8) | 75 |
| 78 | `08-03b nb c5` (셀6) | 75 |
| 79 | `08-05 nb c7` (셀8) | 75 |
| 80 | `09-07 nb c7` (셀8) | 75 |
| 81 | `11-04 nb c10` (셀11) | 75 |
| 82 | `08-13 nb c3` (셀4) | 74 |
| 83 | `11-03 nb c4` (셀5) | 74 |
| 84 | `08-03 nb c9` (셀10) | 73 |
| 85 | `08-11 nb c7` (셀8) | 73 |
| 86 | `09-05 nb c5` (셀6) | 73 |
| 87 | `09-08 nb c7` (셀8) | 73 |
| 88 | `04-08 nb c5` (셀6) | 71 |
| 89 | `06-10 nb c1` (셀2) | 71 |
| 90 | `08-01 nb c3` (셀4) | 71 |
| 91 | `08-03 nb c5` (셀6) | 71 |
| 92 | `08-03b nb c7` (셀8) | 71 |
| 93 | `06-03 nb c3` (셀4) | 70 |
| 94 | `11-08 nb c4` (셀5) | 70 |
| 95 | `03-13c nb c1` (셀2) | 69 |
| 96 | `04-10 nb c5` (셀6) | 69 |
| 97 | `08-11 nb c11` (셀12) | 69 |
| 98 | `08-14 nb c7` (셀8) | 69 |
| 99 | `11-02 nb c6` (셀7) | 69 |
| 100 | `11-06 nb c8` (셀9) | 69 |
| 101 | `01-13 nb c3` (셀4) | 68 |
| 102 | `05-09 nb c10` (셀11) | 68 |
| 103 | `07-01 nb c3` (셀4) | 68 |
| 104 | `08-03b nb c9` (셀10) | 68 |
| 105 | `04-01 nb c11` (셀12) | 66 |
| 106 | `06-07 nb c1` (셀2) | 65 |
| 107 | `08-03b nb c1` (셀2) | 65 |
| 108 | `04-09 nb c5` (셀6) | 64 |
| 109 | `02-06 nb c3` (셀4) | 63 |
| 110 | `06-09 nb c5` (셀6) | 63 |
| 111 | `08-12 nb c5` (셀6) | 63 |
| 112 | `11-01 nb c4` (셀5) | 63 |
| 113 | `11-01 nb c14` (셀15) | 63 |
| 114 | `03-07 nb c9` (셀10) | 62 |
| 115 | `08-15 nb c5` (셀6) | 62 |
| 116 | `10-05 nb c7` (셀8) | 62 |
| 117 | `03-14 nb c3` (셀4) | 61 |
| 118 | `05-04 nb c3` (셀4) | 61 |
| 119 | `06-08 nb c9` (셀10) | 61 |
| 120 | `08-10 nb c11` (셀12) | 61 |
| 121 | `11-07 nb c4` (셀5) | 61 |
| 122 | `11-07 nb c8` (셀9) | 61 |
| 123 | `06-09 nb c1` (셀2) | 60 |
| 124 | `06-10 nb c3` (셀4) | 60 |
| 125 | `10-06 nb c9` (셀10) | 60 |
| 126 | `10B-01 nb c3` (셀4) | 60 |
| 127 | `10B-02 nb c5` (셀6) | 60 |
| 128 | `11-05 nb c12` (셀13) | 60 |

*본 보고서는 강의 파일을 수정하지 않는 읽기 전용 감사 결과입니다. 모든 줄 번호는 2026-11-29 작업 트리 기준입니다.*
