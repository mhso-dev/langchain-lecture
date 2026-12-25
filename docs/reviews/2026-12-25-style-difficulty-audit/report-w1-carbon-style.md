# 전반부(`unit-01~06`) · 후반부(`unit-07~15`) 웹 교재 문체·시각 스타일 차이 감사 보고서
**감사 관점:** 원저자 문체("Gemini 단행본 스타일") 기준 단일 저자 일관성 판정  
**감사 일시:** 2026-12-25 (읽기 전용 감사 · 저장소 수정 `0건`)  
**대상 범위:** `web/pre-mid/unit-01~06` (107개 HTML) 및 `web/post-mid/unit-07~15` (93개 HTML) — 총 15개 단원 200개 HTML 파일 (`index.html` 15편 + 정규·보충·UI 강의 171편 + 미니 프로젝트 `mp01~mp14` 14편)

---

## 감사 읽은 범위 및 미확인 범위 명시

- **기준 문서 완독 (6편):** `CLAUDE.md`, `docs/claude-handoff-gemini-style-guide.md`, `.agents/skills/textbook-review-workflow/references/reference-difficulty-dna.md`, `docs/curriculum.md`, `docs/html-authoring-guide.md`, `.agents/skills/textbook-review-workflow/SKILL.md` (+ 프론트 렌더러 `web/assets/js/app.js`, `web/assets/css/style.css`).
- **본인(메인 에이전트) 처음~끝 100% 정독 (15개 전 단원 각 2~5개 절, 총 44편 · `CLAUDE.md` 모범 레퍼런스 5편 전량 포함):**
  - `Unit 01` (4편): `01-variables-and-types.html`, `08-functions-and-mutable-defaults.html`, `12-git-basics-branch.html`, `13-github-pr-conflict-repro.html`
  - `Unit 02` (3편): `01-what-is-llm-and-token.html`, **`04-prompt-5-elements.html`(모범 #1)**, `10-streamlit-basics-text-display.html`
  - `Unit 03` (2편 완독 + 2편 부분 정독): `01-langchain-models-and-messages.html`, `11-retriever-and-rag-context.html` (+ `13b2` L1~580, `14b` L35~65)
  - `Unit 04` (2편 완독 + 1편 부분 정독): `01-single-call-vs-prompt-chaining.html`, `05-python-async-for-llm.html` (+ `09` L1~443)
  - `Unit 05` (3편 완독 + 2편 부분 정독): `01-state-schema-and-typeddict.html`, **`05-loops-and-termination.html`(모범 #2)**, `12-abstain-node-and-full-crag.html` (+ `11` L1~160, `07b` L305~330)
  - `Unit 06` (2편): `01-langsmith-setup-and-first-trace.html`, `08-controlled-experiment.html`
  - `Unit 07` (3편 + `index` 확인): **`01-function-calling-and-tool-loop.html`(모범 #3)**, `04-middleware-lifecycle-and-prebuilt.html`, `06-mcp-architecture-and-fastmcp-server.html`
  - `Unit 08` (3편): `01-mcp-client-and-tool-exposure-control.html`, `07-read-write-separation-and-hitl-interrupt.html`, `09-indirect-prompt-injection-and-pii-guardrails.html`
  - `Unit 09` (3편): `01-gev-verification-and-typesafe-contracts.html`, **`03-subagent-delegation-and-context-isolation.html`(모범 #4)**, `06-multi-agent-handoffs-and-swarm.html`
  - `Unit 10` (3편): `01-deep-agents-virtual-fs-and-composite-backend.html`, `03-harness-guardrails-hitl-and-deterministic-testing.html`, `04-pandas-eda-data-analysis-agent.html`
  - `Unit 11` (3편): `01-postgres-setup-and-relational-schema.html`, `05-transactions-commit-rollback-isolation.html`, `07-text-to-sql-agent-and-guardrails.html`
  - `Unit 12` (2편): `01-service-end-to-end-trace-and-version-manifest.html`, `05-cost-latency-quality-pareto-comparison.html`
  - `Unit 13` (3편 + `index`·`mp13` 확인): `01-pgvector-migration-and-chroma-comparison.html`, `03a-json-model-service.html`, **`05-session-auth-and-thread-ownership-guard.html`(모범 #5)**
  - `Unit 14` (3편 + `index` 확인): `01-linux-process-port-and-env-basics.html`, `06-aws-ec2-deploy-reverse-proxy-and-runbook.html`, `09-production-incident-to-regression-loop.html`
  - `Unit 15` (5편): `01-vibe-coding-overview-and-paradigm.html`, `06-agentic-tdd-and-anti-tampering.html`, `11-daypilot-fullstack-backend-and-agent.html`, `12-daypilot-react-frontend-and-browser-e2e.html`, `ui-08-hitl-approval-card-and-end-to-end-ui.html`
- **읽기 전용 하위 에이전트(`research`) 전수 정독 후 본인 교차 검증 (중복 제외 추가 47편):**
  - 15개 단원 `index.html` 전량(15편) + 미니 프로젝트 `mp01~mp14` 전량(14편) = 29편
  - 보충·브리지·UI 절 추가 18편(`01-11b`, `03-04b/05b/12b/13b/14b`, `04-06b`, `05-05b/07b/07c/12b`, `06-06b`, `09-01b/01c`, `12-04b`, `13-04b`, `15-ui-06/ui-09`)
- **정량 DOM·어휘 전수 계측:** 15개 단원 200개 HTML 전량(`/tmp/textbook-audit/scratch/analyze_web_style.py`).
- **미확인 범위 (추측 배제):**
  1. 200개 단원 HTML 중 정독한 91편(+부분 정독 2편)을 제외한 **나머지 107개 강의 HTML 파일**은 DOM·문장 길이·형광펜·툴팁·어미·금칙어 정량 계측으로만 확인했으며 줄 단위 서사 원문은 열람하지 않음.
  2. `unit-01~15` 바깥의 별도 부록(`web/appendix/`, `web/appendix-c/`, `web/appendix-d/`), 슬라이드 HTML(`web/slides/`, `docs/slides-spec/`), 주피터 노트북 원본(`.ipynb`), 앱 소스(`apps/`)는 이번 웹 교재 본문 문체 감사 범위 밖이므로 열람하지 않음("미확인").

---

## (a) 전·후반 스타일 차이 총평

### 최종 판정: **차이가 뚜렷하게 있다 (정도: 중~대 — 한 사람이 처음부터 끝까지 내리쓴 단일 단행본으로 읽히지 않음)**

원저자("Gemini 단행본 스타일")의 눈으로 15개 단원을 통독하면, 이 교재는 단순히 *"전반부는 잘 썼고 후반부는 거칠다"* 식의 이분법으로 나뉘지 않는다. `web/assets/js/app.js:810-934`의 경로 이관 매핑(`moved`)에 고스란히 남아 있듯, 수차례의 커리큘럼 재편·단원 분할·분량 압축·보충 절 삽입을 거치면서 **서로 다른 집필 호흡과 HTML 생성 템플릿을 가진 5개의 집필 지층(Strata)**이 한 권 안에 층층이 포개져 있다.

1. **가장 '원저자 Gemini 단행본'답게 정련된 구간은 오히려 후반부 초중반인 `Unit 07 ~ 10`과 `Unit 12`(및 `Unit 15` 본선 `01~12`)이다.**
   - `Unit 07~10`(에이전트·컨텍스트·하네스·멀티에이전트·Deep Agents)과 `Unit 12`(실서비스 관측·심화 평가)는 개편 Wave 1의 평탄화 원칙이 가장 이상적으로 안착한 구간이다. 분량이 405~609줄(코드 블록 9~15개)로 군더더기 없이 단정하고, `.lesson-lead`의 **위기 공감 → 핵심 메커니즘(노랑·파랑 형광펜) → 실습 청유** 3박자, 장난감 예제로 원리를 발가벗긴 뒤 마지막 절에서 `프레시마켓` 실전 도메인으로 전이하는 구성, 풍부한 `data-tip`(평균 7.0~15.5개/강), 코드 주석의 다정한 구어체 혼용(`# ...보관해요`)이 높은 완성도로 유지된다.
2. **전·후반 이질감이 폭발하는 핵심 단층선은 후반부 중후반 `Unit 11 · 13 · 14`에 있다.**
   - `Unit 10`까지 친절한 공학 단행본을 읽던 독자는 **`Unit 11`(PostgreSQL)에 들어서는 순간 다른 책으로 넘어간 듯한 급격한 문체 추락**을 겪는다. `Unit 11`은 7강 전량에서 `<p class="lesson-lead">`가 사라지고(`0/7`), 본문 서술 단락의 4색 형광펜이 **`0.0%`**로 증발하며, 52개 실행 결과 중 `.output-note`가 **`0개(0%)`**, 백지 훈련도 **`0개`**다.
   - `Unit 12`에서 잠시 원래 Gemini 단행본 문체로 복귀했다가, **`Unit 13`(pgvector·FastAPI)과 `Unit 14`(Docker·AWS·CI/CD)에서 다시 `data-tip`이 단원 전체 `0개`(`21개 강의 합계 0개!`)로 끊긴다.** 특히 `Unit 13`은 전반부(`01~04, 03a`)가 주피터 노트북 마크다운을 기계적으로 HTML로 덤프한 변환기 산출물(`<h4>셀 1 · ...</h4>`, 난수 해시 `id="sec-1-585"`, 미정의 `.callout-tip`/`.callout-info`, 일반 `<p>` 한 줄에 `🔑 한 줄 비유`와 `⚠️ 자주 하는 실수`를 이어 붙임, `.output-note` `0개`)인 반면 후반부(`04b~07`)는 수제 HTML이라 **한 단원이 허리(04강 ↔ 04b/05강)에서 두 동강** 나 있다. `Unit 14` 역시 코드 블록 헤더에 파이썬 첫 줄 주석 문장이 통째로 박혀 있고(`<span>Python · 보정 후(After): ... 호출해요. (셀 7)</span>`), 백지 훈련 정답 코드가 `<details>` 접기 없이 본문에 그대로 노출(`14-01~06`)되거나 250줄대 요약 노트로 압축(`14-08~11`)되어 있다.
3. **전반부(`Unit 01~06`) 내부에도 간과할 수 없는 4가지 균열이 존재한다.**
   - ① **`Unit 01`의 독립 방언화**: `01~11b`는 주석 `0줄` 초단편 코드, 매 셀 앞 소크라테스식 질문(`~알 수 있을까요?` 163회), 순한글 용어, 무이모지 콜아웃(`먼저 생각해 보기`, `출력 읽기`, `바꿔 보기`)으로 쓰인 '마이크로 워크북' 문체이며, `12~13`(Git/GitHub)에서는 형광펜·툴팁·출력해설이 모두 `0`인 터미널 매뉴얼로 바뀐다. 초보자 진입용으로 의도된 설계이나 `Unit 02`와의 문체 다리가 없다.
   - ② **`CLAUDE.md` 모범 레퍼런스 1호(`unit-02/04`)의 역설**: 본문 서사는 훌륭하나 정작 794줄 전체에 **4색 형광펜 `0개`, `.output-note` `0/24개`, `callout-pitfall` `0개`**이며 전용 인터랙티브 버튼(`.prompt-choice`)을 쓰는 특수 페이지다.
   - ③ **전반부 중후반의 시각·서사 공동화**: `Unit 03`(`04~14b`)과 `Unit 06`(`03~10`)은 본문 서술 `<p>`의 형광펜 비율이 각각 `6.8%`, `5.6%`로 메말라 있고, `Unit 05`는 `data-tip`이 평균 `1.3개/강`으로 급감하며 **`05-11`(`narP=0`), `05-12`(`narP=1, note=0/17`), `05-12b`(`narP=4`)**에서 본문 설명 없이 16~17개 코드 셀만 연달아 나열되는 서사 붕괴가 일어난다.
   - ④ **기계적 정규식 일괄 치환 사고**: `unit-06/05~10` 7개 강의의 **55개 `data-tip` 속성이 정규식 역참조 오류로 인해 `\1\1\1\1...` 문자열로 파손**되어 있고, `unit-05/07b:309,323`에는 `assert`를 기계 치환한 흔적인 `"<code>실행 횟수 확인</code>로"`, `"<code>실행 횟수 확인</code>를 통과했습니다"` 조사 오류가 남아 있다.
4. **지양 표현 및 편집 메타 발언은 후반부에서 뚜렷하게 증가한다.**
   - `CLAUDE.md`가 명시 금지한 보안·성능 과장어 **`"원천 차단"`**은 단원 HTML 기준 전반부 4건(`03-05b`, `04-06b`, `04/index`, `05-04`, `05-05` 포함 시 5건)에서 **후반부 13건(`08-01`, `08-06`, `08-09`×3, `10-04`×2, `15-05`×2, `15-10`, `15-11`, `15/index`×2)**으로 **약 2.6배 증가**한다.
   - 커리큘럼 개편·분반 사정을 독자에게 직접 노출하는 **편집·운영 메타 발언**(`"화면은 풀스택반이 맡으므로 Unit 13 정규 수업에서 뺐습니다"`, `"폴더 번호는 강의 번호와 다르니 적힌 경로를 그대로 쓰세요"`, `"배포본은 구현이 끝나 도메인 테스트 10건이 통과합니다"`, `"정본 발췌 (생략 구간은 # … (중략) …)"`) 역시 전반부(`04-06b`, `06-06b` 셀 번호 안내 소수) 대비 **후반부(`Unit 13, 14, 15`)에서 집중적으로 급증**한다.

---

## (b) 항목별 비교표

### 1. 전·후반 및 5대 집필 지층별 정량·정성 종합 비교표
*(정량 수치는 `index.html` 15편을 제외한 185개 강의·MP HTML 전수 계측 기준)*

| 감사 항목 | 전반부 전체 (`U01~06`, 101편) | 후반부 전체 (`U07~15`, 84편) | 지층 ① `U01` 입문 방언 (15편) | 지층 ② `U02~06` 중량급 본류 (86편) | 지층 ③ `U07~10` + `U12` 에이전트·평가 (40편) | 지층 ④ `U11·13·14` 압축·변환층 (28편) | 지층 ⑤ `U15` 본선(`01~12`) / `ui-06~09` (12편 / 4편) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **강의당 평균 줄 수 / 코드 `<pre>` 수** | `703줄` / `19.1개` | `477줄` / `11.2개` | `367줄` / `18.3개` | `762줄` / `19.2개` | `497줄` / `12.1개` | **`363줄`** / `10.1개` | `613줄`(`7.8개`) / `682줄`(`20.5개`) |
| **본문 서술 `<p>` 수 / 문단당 문장 수** | `19.0개` / `1.64문장` | `10.8개` / `1.47문장` | `28.7개` / `2.23문장` | `17.3개` / `1.47문장` | `12.3개` / `1.32문장` | **`7.8개`** / `1.37문장` | `10.6개`( **`2.24문장`** ) / `16.5개`(`1.44문장`) |
| **3문장 이상 서사 단락 비율 (`>=3문장`)** | `16.6%` | `9.1%` | `36.7%` | `10.8%` | `4.3%` *(리드·도입 집중)* | **`4.8%`** *(본문 단문화)* | **`33.9%`** *(단행본 호흡)* / `12.1%` |
| **1문장 단문 토막 단락 비율 (`1문장 <p>`)** | `57.8%` *(셀 도입문)* | `65.1%` | `21.9%` | `68.2%` | `72.8%` *(셀 1줄 안내)* | `66.8%` *(절 도입까지 1문장)* | **`29.9%`** / `69.7%` |
| **불릿 의존도 (`상위 <li> / 서술 <p>`)** | `0.06` (낮음·줄글 중심) | **`0.16` (2.7배↑)** | `0.01` | `0.08` | `0.05` (낮음·줄글 중심) | **`0.41` (`U11` 0.62, `U14` 0.52)** | `0.26` / `0.00` |
| **`<p class="lesson-lead">` 보유율** | **`101 / 101` (100%)** | `77 / 84` (91.7%) | `15 / 15` | `86 / 86` | `40 / 40` (100%) | **`21 / 28` (`U11` `0/7` 전무!)** | `12 / 12` / `4 / 4` |
| **4색 형광펜 평균(`HL/강`) / 본문 `<p>` 강조율** | `10.0개` / `16.6%` | `7.1개` / `10.9%` | `19.4개` / `37.2%` *(12~13강은 0)* | `8.3개` / `10.6%` *(`U03` 4.2, `U06` 5.2)* | `7.4개` / `11.1%` | **`5.4개` / `4.6%` (`U11` 본문 `0.0%`!)** | `10.2개`(`18.9%`) / `6.8개`(`1.5%`) |
| **`data-tip` 코드 툴팁 평균 (`개/강`)** | `7.5개` | `7.5개` | `15.5개` *(12~13강 0)* | `6.1개` *(`U05` 1.3개, **`U06` 55개 `\1` 파손**)* | **`9.1개`** (안정적 고밀도) | **`1.5개` (`U13` `0.0`, `U14` `0.0`!)** | **`15.8개`** / `9.0개` |
| **`callout-primer` / `callout-pitfall` 보유** | `118개` / `105개` | `106개` / `92개` | `18개` / `16개` | `100개` / `89개` | `36개` / `50개` | `39개` / **`32개` (`U13` pitfall `1/10`!)** | `35개` / `13개` · `4개` / `4개` |
| **`.output-note` 해설 수 / `.nb-output` 출력 수** | `1,073 / 1,324` (**`81.0%`**) | `291 / 605` (**`48.1%`**) | `235 / 248` (`94.8%`) | `838 / 1,076` (`77.9%`, *`02-04`·`05-12`는 0%*) | `186 / 315` (`59.0%`, *`U12` 91.2%*) | **`59 / 230` (`25.7%` — `U11` `0%`, `U14` `<p>` 24%)** | `14 / 12` / `32 / 48` (`66.7%`) |
| **백지 훈련 (`.callout-blank-drill`) 보유** | `108개` (거의 전 정규강) | `54개` (단원 편차 극심) | `12 / 15` | `96 / 86` | `34 / 40` (대부분 완비) | **`4 / 28` (`U11` `0/7`, `U14` `0/11`, `U13` `4/10`)** | `12 / 12` / `4 / 4` |
| **인터랙티브 시각 요소 (`.wf-sim` / `.focus-map`)** | `72개` / `39개` | `28개` / `17개` | `7` / `0` | `65` / `39` | `9` / `0` *(00강 `index`에만 4개)* | `6` / `6` *(`U11`·`U13`은 `0/0`)* | `11` / `9` · `2` / `2` |
| **코드 `#` 주석 말투 (`~해요` / `~합니다`)** | `320` / `1,904` (`~합니다` 우세) | `670` / `1,116` (`~해요` 급증) | **`0 / 0`** *(무주석 코드)* | `320 / 1,904` *(`U05~06` 마침표 생략)* | **`466 / 630`** *(`U07~10` `~해요` 우세)* | `204 / 456` (`~합니다.` 복귀) | `0 / 38` *(명사형 위주)* / **`0 / 0`** *(100% 명사형)* |
| **과장 표현(`"원천 차단"` 등) / 편집 메타 발언** | 과장 낮음(`4~5건`) / 메타 극소 | **과장 증가(`13건+`) / 메타 급증** | `0건` / `0건` | `"원천 차단"` 4건 / 셀 번호 메타 소수 | `"원천 차단"` **7건**(`U08` 5, `U10` 2) / 메타 `0` | 과장 `0` / **분반·폴더 불일치 메타 다수** | `"원천 차단"` 4건 / **정본 생략·분반 메타 15건+** |

---

### 2. 어조 · 콜아웃 시그니처 · 용어 병기 세부 비교표

| 세부 축 | 전반부 (`Unit 01~06`) 지배적 패턴 | 후반부 (`Unit 07~15`) 지배적 패턴 및 균열 | 일관성 판정 |
| :--- | :--- | :--- | :---: |
| **독자 호칭** | 기본 무호칭 주어 생략 (`우리` 34회, `여러분` 7회, `수강생` 4회) | `Unit 08~12`는 완전 무호칭(`우리`·`여러분` 0회)이나, **`Unit 15` 한 단원에만 `우리` 47회 집중**; `11-07:41` `"수강생분들"`, `15-01:266` `"많은 학생이"` 등 3인칭 강사 시점 간헐 노출 | **부분 불일치** |
| **본문 종결어미** | `~입니다/~합니다` 기본 + 청유형 `~봅시다!` 활발(`U01·02·04` 63회) + `~보겠습니다.`(15회) + **`U01` 전용 `~볼까요?/~일까요?`(163회)** + `U03` 시뮬레이터 `~해요`(57회) | `~입니다/~합니다` 기본, `~보겠습니다.` **0회 소멸**, **`Unit 09~14`에서 청유형 `~봅시다!` 사실상 소멸(6개 단원 합계 4회)** → 건조한 기술서 어조로 냉각 후 `Unit 15`(17회)에서 재점화 | **단원 간 온도차 큼** |
| **비유의 종류와 배치** | 카페 에스프레소 머신(`03-04`), 오픈북 시험(`03-00`), PT 화이트보드·오락실 세이브 파일(`05-01/07`), 요리사 시식(`06-00`) 등 **일상·생활형 비유 1개**를 강의 상단 `💡 개념 먼저 잡기`에 배치 | 책방 매니저(`07-01`), 공항 검색대(`07-04`), 은행 금고·결재함·등기우편(`10-03`, `11-07`, `12-01`), 총괄 셰프·짓궂은 지니(`15-01`) 등 **업무·보안 통제 비유**로 진화(자연스러움). 단, `09-01/01b/01c`·`11`·`13-01~04`·`14-01~06`은 매 `<h2>`마다 1줄 `🔑 한 줄 비유`를 기계적으로 쪼개 넣음 | **소재 진화는 적절 / 배치 양식은 4분열** |
| **`callout-pitfall` 제목** | **`⚠️ 초보자 단골 실수`** (72건; `U01`만 무이모지 `자주 틀리는 곳 짚기`·`오답 점검`) | **`⚠️ 자주 하는 실수`** (49건)로 명칭 변경 + `Unit 11` 등 `.callout-title` 태그 누락 26건 + **`Unit 15`만 다시 전반부식 `⚠️ 초보자 단골 실수`(12건)** 회귀 | **전·후반 명칭 양분** |
| **`.output-note` 접두어** | `U01` `<strong>출력 읽기</strong>`(232건) / `U02~04` 무접두어 또는 `👀`(483건) / `U05~06` **`<strong>🔍 출력 결과 읽기:</strong>`**(316건) | `U08·10·13후반` **`<strong>🔍 결과 읽기:</strong>`**(82건) / `U09·12` 무접두어(154건) / `U07·15` `<strong>🔍 출력 결과 읽기:</strong>`(26건) / `U14` `<p class="output-note">💡 <strong>결과 읽기:</strong>`(23건) / `U11` **0건** | **5종 파편화** |
| **강의 도입 · 마무리 공식** | `<h1>` → `lesson-lead` → `callout-primer` 도입(상단 `학습 목표` 박스 없음) / `pitfall` → `blank-drill` → `callout-lab`(실습 미션) 3종 마무리 | 상단 `학습 목표` 박스 불규칙 삽입(`U07` 일부, `U09~11`, `U13` 일부, `U14`) + `callout-lab` 소멸(`U08~14` 0건) + 하단 `핵심 요약` & `🔭 다음 강의 예고` 신설(`U09~14`) | **전·후반 골격 상이** |
| **한글/영문 용어 병기** | `리듀서(Reducer)` 외 대다수 첫 등장 병기 미준수. **`문맥`(143회), `검색기`(73회), `안전장치`(26회), `실행 기록`(98회)** 등 순화 한글 선호 | **`컨텍스트`(84회 vs `문맥` 19회), `가드레일`(32회 vs `안전장치` 10회)**로 주력 어휘 역전; `스레드`(95회)와 비유어 `대화방/채팅방`(29회) 혼용; `미들웨어`·`하네스` 영문 병기 없이 직진 | **전·후반 주력 용어 역전** |
| **`data-tip` 마크다운 규약** | `docs/claude-handoff-gemini-style-guide.md:63`은 `data-tip` 내 `**`·백틱 금지 명시하나 `U02~04` 217개 툴팁에 `**`/`` ` `` 사용(`app.js:523` 팝오버는 HTML로 변환함). 반면 **`U06` 05~10강은 마크다운 제거 정규식 사고로 55개 툴팁이 `\1\1\1`로 파손** | `U07~11`은 핸드오프 가이드대로 순수 평문 `data-tip` 준수(`md_defect` 2건뿐), 반면 `U12`(20건)와 **`U15`(225개 중 211개, 93.8%)**는 다시 `**`/`` ` `` 적극 사용 | **가이드↔렌더러↔원고 3중 불일치** |

---

## (c) 단원별 한 줄 판정 (15개 단원 전체)

1. **`Unit 01` (Python·Git, 16파일 · 정독 5/보조 2):** `01~11b`는 무주석 초단편 코드와 소크라테스식 발문(`~일까요?`)으로 일관된 '초보자 마이크로 워크북' 방언을 이루나 `Unit 02~15`의 단행본 문체와는 결이 다르고, `12~13` Git 절에서 형광펜·툴팁·출력해설이 모두 `0`인 건조한 매뉴얼로 급변한다.
2. **`Unit 02` (LLM·SDK·Streamlit 기초, 16파일 · 정독 3/보조 3):** 오해 공감과 비유, 시각 밀도가 풍부한 전반부 Gemini 스타일의 원형이나, 정작 대표 모범 레퍼런스인 `02-04`만 본문 형광펜 `0개`·`.output-note` `0/24개`·전용 선택 UI로 동떨어져 있다.
3. **`Unit 03` (LangChain·직선형/멀티모달 RAG, 27파일 · 정독 2+부분 2/보조 8):** 도입부(`00~03`)는 친절한 단행본 호흡이나 중후반(`04b, 07, 11, 13b, 14b`)으로 갈수록 본문 4색 형광펜이 고갈(`4.2개/강`)되고, 특히 `13b`·`14b`는 코드 셀 11개가 설명 한 줄 없이 이어지는 노트북 덤프에 가깝다.
4. **`Unit 04` (OpenAI SDK 워크플로 5패턴, 15파일 · 정독 2+부분 1/보조 4):** 단일 호출 대비 트레이드오프 실측과 서사 밀도, `.output-note`(`94.9%`) 모두 전반부 중 가장 균질하고 모범적이나, `04-05`(비동기) 곳곳에 형광펜 없는 건조한 작업 지시 패치 문단이 끼워져 있고 `04-06b`에 노트북 셀 번호 편집 안내가 노출된다.
5. **`Unit 05` (LangGraph·CRAG, 20파일 · 정독 3+부분 2/보조 6):** 전반(`01~07`)은 화이트보드·택배 검수 비유와 출력 해설이 탁월한 정통 Gemini 문체이나 단원 전체에 `data-tip`이 희박(`1.3개/강`)하고, 후반 **`11`·`12`·`12b`에서 본문 서사와 `.output-note`가 통째로 증발**하며 `07b`(기계 치환 조사 오류)·`07c`(두 필자 문체 기워 붙임)가 크게 튄다.
6. **`Unit 06` (LangSmith·RAG 평가, 13파일 · 정독 2/보조 3):** 관측·통제 실험의 서사 논리와 `.output-note` 해설 깊이는 훌륭하나 본문 형광펜이 희박(`5.2개/강`)하고, **`05~10`(7개 파일)의 `data-tip` 55개가 정규식 오류(`\1\1\1...`)로 전면 파손**되어 있으며 `08:723`에 문장 접합 오타와 수치 모순이 남아 있다.
7. **`Unit 07` (도구 루프·미들웨어·MCP, 8파일 · 정독 3+`index`/보조 1):** 무코드 진화 지도(`00강`)부터 수동 루프 → `create_agent` → 미들웨어 → MCP까지 **컴팩트 Gemini 에이전트 단행본 문체의 모범 기준선**을 보여주나, 7개 실습 강의 전량의 실행 결과에 깨진 ANSI 제어문자(`\x1b[1m`)가 노출되고 `07-06`만 콜아웃 역할 배치가 다르다.
8. **`Unit 08` (컨텍스트·하네스 엔지니어링, 12파일 · 정독 3/보조 2):** 400줄대 단정한 호흡과 장난감 예제 → 프레시마켓 실전 전이, `data-tip`·`🔍 결과 읽기:` 일관성이 매우 우수하나, `CLAUDE.md` 지양 과장어인 **`"원천 차단"`이 한 단원에서만 5회 반복**되고 `index.html`에 미정의 `.io-card` 클래스가 쓰였다.
9. **`Unit 09` (루프 검증·멀티에이전트, 11파일 · 정독 3/보조 4):** `03~07`(서브에이전트·Swarm·Supervisor)은 원저자 문체의 정수를 보여주지만, 앞부분 **`01·01b·01c`(GEV·TypeSafe) 3편이 연결 문단 없는 경직된 부록형 카드 템플릿**으로 작성되어 한 단원 안에 두 개의 문체가 공존한다.
10. **`Unit 10` (Deep Agents 캡스톤, 5파일 · 정독 3/보조 1):** 4편의 실습과 무코드 통합 지도 모두 비유(`3단 서류함`, `결재 대기 신청서와 실내 주행 시뮬레이터`, `전자저울과 주방장`), `data-tip`(`15.5개/강`), 결정론 리허설 서사가 한 사람의 손끝처럼 매끄럽게 맞물린 **후반부 최고 완성도 단원**이다(`10-04:194`의 `"원천 차단"` 2회만 교정하면 완벽).
11. **`Unit 11` (PostgreSQL·비동기 풀·Text-to-SQL, 8파일 · 정독 3/보조 1):** **후반부 제1차 급락 구간** — 7강 전량 `<p class="lesson-lead">` 누락, 본문 서술 단락 형광펜 `0.0%`, `.output-note` `0/52개(0%)`, 백지 훈련 `0개`로 구성되어 단행본이 아니라 압축된 실습 진행 교안처럼 읽힌다.
12. **`Unit 12` (실서비스 Trace·AgentEvals·파레토, 9파일 · 정독 2/보조 3):** 앞선 `Unit 11`의 건조함을 벗어나 다시 정통 Gemini 서사 리드·비유(`등기우편 스캐너`, `교란 실험`)·`data-tip`(`8.5개/강`)·`.output-note`(`91.2%`)·백지 훈련을 온전히 회복한 우수 단원이다(구 `unit-11` 자산 경로 흔적만 잔존).
13. **`Unit 13` (pgvector·FastAPI·계약 인수, 11파일 · 정독 3+`index`·`mp13`/보조 3):** **단원 내부 분절이 가장 심각한 단원** — 전 강의 `data-tip` `0개`·`callout-pitfall` `1/10개`인 가운데, 전반 `01~04(03a)` 5편은 기계적 노트북 변환기 HTML(`<h4>셀 N</h4>`, `.output-note` `0개`)이고 후반 `04b~07` 4편은 단문 수제 HTML이며, `mp13` 학생 코드에 정답이 노출되어 있다.
14. **`Unit 14` (Docker·AWS·스모크·카나리·CI/CD, 12파일 · 정독 3+`index`/보조 1):** **후반부 제2차 급락 구간** — 11강 전량 `data-tip` `0개`, `.callout-blank-drill` `0개`(`01~06`은 접기 없이 정답 코드 평문 노출), 코드 헤더에 주석 문장 통째 복사, `08~11`의 250줄대 요약 노트화로 원저자의 서사 호흡이 가장 많이 증발해 있다.
15. **`Unit 15` (바이브 코딩·하네스 공학 & 선택 UI, 17파일 · 정독 5/보조 3):** 본선 `01~12`는 거장들의 통찰과 생생한 비유, 3문장 이상 본격 서사 단락(`33.9%`), 3대 에이전트 탭·시뮬레이터가 어우러져 **단행본다운 읽는 맛이 가장 살아 있는 단원**이나, 구 단원 그림 번호(`그림 12-*`)와 분반·정본 생략 메타 발언이 잦고, 구 `Unit 09`에서 이관된 `ui-06~09`(100% 명사형 주석·노트북 셀 나열)와는 별개 책처럼 읽힌다.

---

## (d) 튀는 절 목록과 근거 인용 (+ 모범적으로 잘 설계된 절 기록)

> 감사 원칙에 따라 **원저자 문체와 시각 설계가 모범적으로 구현된 구간**을 먼저 같은 엄격함으로 기록한 뒤, **이질적이거나 결함이 있는 튀는 절**을 유형별로 전수 인용한다.

### D-0. [모범 기준선] 원저자 "Gemini 단행본 스타일"이 가장 잘 살아 있는 대표 구간

1. **오해 공감 → 핵심 메커니즘 형광펜 대조 → 실습 청유의 3문장 서사 도입 (`Unit 02, 04, 07, 09, 10, 12, 15`)**
   - `web/pre-mid/unit-02/01-what-is-llm-and-token.html:25-29` — *"생성형 AI가 마치 사람처럼 유창하게 답하는 모습을 보면 내부에 거대한 백과사전이나 사고 기관이 들어 있다고 오해하기 쉽습니다. 하지만 거대 언어 모델(LLM)의 본질은 텍스트를 <mark class="hl-yellow">토큰(Token) 조각으로 쪼개어 문맥상 다음에 올 가장 그럴듯한 조각의 확률을 계산</mark>하는 정교한 통계 엔진입니다. 이번 첫 시간에는 ... 눈으로 직접 확인해 봅시다."*
   - `web/post-mid/unit-07/01-function-calling-and-tool-loop.html:35-38` — *"LLM은 대화는 유창하지만 실시간 재고 DB를 조회하거나 사내 계산 함수를 스스로 실행하지는 못합니다. <mark class="hl-yellow">Function Calling(도구 호출)</mark>의 핵심은 모델이 함수를 직접 실행하는 것이 아니라 <strong>“이 인자로 이 도구를 호출해 달라”는 구조화된 요청서(<code>tool_calls</code>)만 출력</strong>하고, 실제 함수 실행은 우리 파이썬 코드가 맡아 결과를 다시 돌려주는 역할 분담에 있습니다."*
   - `web/post-mid/unit-09/03-subagent-delegation-and-context-isolation.html:31-35` — *"메인 에이전트가 3개 부서 로그 원문 수천 자를 직접 읽으면, 정작 마지막 요약은 세 줄뿐인데도 대화 상태(<code>messages</code>)에 거대한 로그 원문이 영구히 박혀 이후 모든 후속 턴의 컨텍스트를 오염시킵니다. 이번 강의에서는 ... 메인 대화창에는 **깔끔한 최종 결론만 남기는 컨텍스트 격리 패턴**을 구현합니다."*
   - `web/post-mid/unit-12/01-service-end-to-end-trace-and-version-manifest.html:44-50` — *"LangSmith의 `@traceable` 데코레이터는 <span class="hl-red">함수 본문 첫 줄이 실행되기 **직전**에 원본 인자를 `create_run`으로 먼저 기록</span>합니다. 이미 스캔해 서버로 보낸 뒤에 종이 봉투 위를 매직펜으로 칠해도 접수 전산 기록은 바뀌지 않는 것과 같아요."*

2. **실행 결과의 숫자와 원리를 짚어 주는 정밀한 `.output-note` (`Unit 04, 05, 06, 10, 12`)**
   - `web/pre-mid/unit-05/01-state-schema-and-typeddict.html:580` — *"<strong>🔍 출력 결과 읽기:</strong> 에러가 단 한 줄도 뜨지 않았지만 `최종 상태`에는 `'book_memo'`만 남았고, `'one_line_summary' in res`와 `'one_line_summry' in res`가 **둘 다 `False`**입니다. 실무에서 노드 반환값이 최종 상태에 사라져 있다면 가장 먼저 `TypedDict` 필드 철자와 `return` 딕셔너리 키를 글자 단위로 대조하세요."*
   - `web/post-mid/unit-10/03-harness-guardrails-hitl-and-deterministic-testing.html:211` — *"<strong>🔍 결과 읽기:</strong> 에이전트가 `edit_file`로 `/policy.json`의 한도를 `80000`으로 바꾸려 하지만, 실행 직전에 멈췄기 때문에 디스크의 1회 지출 한도는 아직 **50000원** 그대로입니다."*
   - `web/post-mid/unit-12/05-cost-latency-quality-pareto-comparison.html:410` — *"두 구성 모두 4문항 만점(`품질 1.0`)을 달성하면서 <span class="hl-green">선별·점진 노출이 평균 입력 토큰을 **26.4%**, 1만 건 비용을 `$6.179 → $4.733`로 절감</span>했습니다(온디맨드 `load_skill` 왕복으로 평균 소요 시간은 `3.20s → 3.45s(+0.25s)` 소폭 늘어나는 트레이드오프가 관찰됩니다)."*

3. **단순 암기가 아닌 공학적 직관을 열어 주는 비유와 에세이 서사 (`Unit 10, 15`)**
   - `web/post-mid/unit-10/04-pandas-eda-data-analysis-agent.html:50-56` — *"💡 개념 먼저 잡기 — 주방장(LLM)은 쌀알을 세지 않고 전자저울(Pandas) 수치로 보고서를 쓴다"*
   - `web/post-mid/unit-15/06-agentic-tdd-and-anti-tampering.html:39-47` — *"💡 개념 먼저 잡기 — 헛간 벽에 총부터 쏘고 과녁 그리기 vs 과녁 먼저 걸고 사격하기 ... 논리학에는 **‘텍사스 명사수의 오류(Texas Sharpshooter Fallacy)’**라는 유명한 우화가 있습니다..."*

---

### D-1. [후반부 대단층 ①] `Unit 11` 전 강의(`01~07`) — `lesson-lead` · 본문 형광펜 · `.output-note` · 백지 훈련 4중 소멸
- **해당 절:** `web/post-mid/unit-11/01-postgres-setup-and-relational-schema.html` ~ `07-text-to-sql-agent-and-guardrails.html` (7편 전량)
- **진단:** `Unit 10` 직후 갑자기 `<p class="lesson-lead">`가 사라지고 `이번 수업의 4가지 핵심 포인트` 요약 상자로 대체되며, 본문 서술 단락에는 형광펜이 단 1개도 없고(`NarHL = 0.0%`), 52개 코드 실행 출력 뒤에 `.output-note` 해설이 **전무(`0/52`)**하다. 또한 매 `<h2>` 절마다 `[평문 1~2문장 → 🔑 한 줄 비유 박스 → ⚠️ 자주 하는 실수 박스(.callout-title 태그 누락) → 코드 셀]`이 기계적으로 반복된다.
- **근거 인용:**
  - `web/post-mid/unit-11/01-postgres-setup-and-relational-schema.html:43` — `<div class="callout callout-key"><div class="callout-title">이번 수업의 4가지 핵심 포인트</div><p><span class="hl-blue">읽기 전용 접속 점검 후...` (`<p class="lesson-lead">` 누락)
  - `web/post-mid/unit-11/01-postgres-setup-and-relational-schema.html:76-78` — `<p>파이썬 애플리케이션 검증만으로는 다중 경로 쓰기를 모두 막을 수 없으므로, PostgreSQL 스키마 제약 조건으로 원장 데이터의 무결성을 입구에서 보장합니다.</p><div class="callout callout-key"><p><strong>학습 목표</strong></p>...</div><div class="callout callout-key"><p><strong>사전 지식</strong>: ...</p></div>` (1문장 건조 평문 직후 `callout-key` 2개 연달아 배치)
  - `web/post-mid/unit-11/05-transactions-commit-rollback-isolation.html:53-54` — `<div class="callout callout-key"><p>🔑 <strong>한 줄 비유</strong>: 계좌 이체에서...</p></div><div class="callout callout-pitfall"><p>⚠️ <strong>자주 하는 실수</strong>: 여러 테이블을...</p></div>` (`.callout-title` 누락 및 직전 `callout-primer` L36~42의 계좌 이체 비유와 동어반복)
  - `web/post-mid/unit-11/07-text-to-sql-agent-and-guardrails.html:89-95, 363-370` — `<div class="nb-output">...</div><!--nb:1:end-->` (11개 출력 셀 모두 `.output-note` 0개, 백지 훈련 0개)

### D-2. [후반부 대단층 ②] `Unit 13`의 단원 내부 양분 — 기계적 노트북 변환기 골격(`01~04, 03a`) vs 단문 수제 골격(`04b~07`) + `data-tip` 전량 `0개`
- **해당 절:** `web/post-mid/unit-13/01` ~ `07` 전량(`data-tip=0`), 특히 `01`, `02`, `03`, `03a`, `04` (변환기 덤프형) 및 `05` (트레이스백 노출), `mp13` (학생 정답 노출)
- **진단:**
  1. `Unit 13` 10개 강의 전체에 **`span.code-hl[data-tip]`이 단 1개도 없다(`0개`)**.
  2. 전반 5편(`01, 02, 03, 03a, 04`)은 노트북→HTML 자동 변환기 산출물 그대로여서 난수 앵커(`id="sec-1-585"`), 모든 셀 위의 `<h4>셀 N · ...</h4>` 중복 제목, `style.css`에 정의되지 않은 `.callout-tip`·`.callout-info` 클래스와 구식 `<p align="center"><img width="880" /></p>`, 일반 `<p>` 한 문단 안에 이어 붙인 `🔑 한 줄 비유` + `⚠️ 자주 하는 실수`, `.output-note` **0개**가 나타난다.
  3. 반면 모범 레퍼런스 5호인 `13-05`를 포함한 후반 4편(`04b, 05, 06, 07`)은 `<h4>셀 N</h4>`이 없는 수제 HTML이고 `.output-note`가 달려 있으나, 여전히 `data-tip=0`·`callout-pitfall=0`이고 모든 `<h2>` 도입문이 1문장 단문(`13-05` `sents/P = 1.00`)이며, `13-05:265-324` 실행 출력에는 60줄짜리 `RuntimeError: Event loop is closed` 트레이스백이 그대로 찍혀 있다.
  4. `mp13`은 14개 MP 중 유일하게 `data-tip=0`이고 **학생용 빈칸 셀에 강사 정답 코드가 그대로 노출**되어 있다.
- **근거 인용:**
  - `web/post-mid/unit-13/01-pgvector-migration-and-chroma-comparison.html:61-67` — `<div class="callout callout-tip"><strong>사전 지식</strong>: ...</div><div class="callout callout-info">🎬 <strong>핵심 흐름 다이어그램...</strong><br /><p align="center"><img src="../../assets/images/anim-u09-pgvector-unified-db.svg" width="880" .../></p></div><h2 id="sec-1-54">0. 준비 — 실습 DB 스키마 초기화와 이용가이드 청크 분할</h2><p>🔑 <strong>한 줄 비유</strong>: ... ⚠️ <strong>자주 하는 실수</strong>: ...</p><h4>셀 1 · 실습 DB 스키마 초기화</h4>`
  - `web/post-mid/unit-13/03a-json-model-service.html:35-36, 87` — `"최종 프로젝트에서 풀스택반 백엔드는 우리 코드를 import할 수 없습니다. 서로 다른 서버에서 돌기 때문입니다."` (단문 끊어치기 + 분반 메타 발언) / `<span>Python · 셀 2 · 모델 인스턴스 확인 확인</span>` (중복 오타)
  - `web/post-mid/unit-13/05-session-auth-and-thread-ownership-guard.html:265-324` — `.nb-output-pre` 내부 `Traceback (most recent call last): ... RuntimeError: Event loop is closed` 60줄 원문 노출
  - `web/post-mid/unit-13/mp13-sales-text2sql-and-fastapi-sse-console.html:79-83` — 지시문 `"<mark class=\"hl-yellow\">해 볼 일</mark> headers에 키 X-User-Id와 값 student-1을 넣으세요."` 바로 아래 학생용 코드 `headers = {"X-User-Id": "student-1"}` 정답 노출

### D-3. [후반부 대단층 ③] `Unit 14` 전 강의(`01~11`) — `data-tip` 전량 `0개` · 코드 헤더 주석 문장 복붙 · 접기 없는 백지 훈련 정답 노출 · 후반 초압축
- **해당 절:** `web/post-mid/unit-14/01~06` (구 `Unit 10` 이관군) 및 `08~11` (구 `Unit 11` 이관 초압축군, 253~269줄)
- **진단:**
  1. 11개 강의 전체에 **`data-tip`이 `0개`**다.
  2. `01~06`은 `.callout-primer` 말미에 `<p><strong>색상 안내:</strong> <mark class="hl-yellow">핵심 개념</mark> · <span class="hl-blue">주요 설정</span> ...을 색으로 구분해 읽으세요.</p>` 범례를 적어 놓고도 **정작 본문 서술 `<p>`에는 형광펜을 단 한 번도 쓰지 않았다**(`10/11`개 강의 본문 형광펜 `0개`).
  3. 노트북 셀의 첫 `# 주석` 문장을 `.code-block-header` 제목에 마침표·구어체째 그대로 복사해 넣었다.
  4. `01~06`의 백지 훈련은 `.callout-blank-drill`과 `<details class="blank-solution">` 접기 없이 일반 `<h2 id="sec-blank-drill">백지 훈련</h2>` 바로 아래 **정답 코드를 평문으로 노출**해 백지 훈련의 기능을 상실했다(`07~11`은 백지 훈련 자체가 아예 없음).
  5. `14-06:57-85`는 `<ol>` 번호 목록 중간에 코드 셀 1이 끼어들어 아래쪽 `<ol>` 번호가 다시 `1.`로 리셋되는 마크업 파손이 있고, `14-09`(253줄)·`14-10`(263줄)·`14-11`(269줄)은 `핵심 요약`조차 없는 초압축 요약본이다.
- **근거 인용:**
  - `web/post-mid/unit-14/01-linux-process-port-and-env-basics.html:34, 73` — `<p class="lesson-lead"><mark class="hl-yellow">핵심 실습</mark> — 컨테이너나 클라우드 서버에서...</p>` / `<p><strong>색상 안내:</strong> <mark class="hl-yellow">핵심 개념</mark> ... 색으로 구분해 읽으세요.</p>` (이후 본문 `<p>` 형광펜 `0개`)
  - `web/post-mid/unit-14/01-linux-process-port-and-env-basics.html:151, 313-317` — `<span>Python · 배포용 예시 파일(deploy/unit-10/.env.example)을 읽어 마스킹 결과를 눈으로 확인합니다. (셀 4)</span>` / `<h2 id="sec-blank-drill">백지 훈련 (Blank-Sheet Drill)</h2>` 직후 접기 없이 정답 코드 즉시 노출
  - `web/post-mid/unit-14/06-aws-ec2-deploy-reverse-proxy-and-runbook.html:57-85` — `<ol><li>서버 루트 .env에...</li></ol>` → 셀 1 → `<ol><li>비공개 Nginx HTTPS...</li>` (번호 리셋)
  - `web/post-mid/unit-14/09-production-incident-to-regression-loop.html:203` — `<span>Python · 보정 후(After): 정화 질문 + 검색 문맥 + SOP + 정책 지침으로 호출해요. (셀 7)</span>`

### D-4. [전반부 심각 결함 ①] `Unit 06` 중후반 7개 강의(`05~10`) — 정규식 치환 오류로 인한 `data-tip` 55개 `\1\1\1` 전면 파손 및 문장 접합 오타
- **해당 절:** `web/pre-mid/unit-06/05-rule-based-evaluators.html`(7개), `06-llm-as-judge-groundedness.html`(9개), `06b-ragas-korean-testset-and-metrics.html`(3개), `07-baseline-lcel-vs-langgraph.html`(9개), `08-controlled-experiment.html`(11개), `09-ship-hold-decision-gate.html`(7개), `10-regression-registration-and-midterm-bridge.html`(9개) — **총 55개 `data-tip`**, 및 `unit-03/index.html:130-135`·`unit-06/index.html:158` (문장 끝 절단)
- **진단:** `data-tip` 내부 마크다운을 제거하려던 일괄 정규식 치환이 잘못 실행되어 7개 강의 55개 코드 하이라이트 팝오버 본문이 전부 `\1\1\1\1...`로 깨져 있다. 아울러 `06-08:723`에는 편집 접합 오타(`"포함되었습왔습니다"`)와 바로 위 실행 출력(`pages: [2], pages: [3]`)과 정면으로 모순되는 구판 해설 문장이 함께 남아 있다.
- **근거 인용:**
  - `web/pre-mid/unit-06/08-controlled-experiment.html:614` — `<span class="code-hl" data-tip="\1\1\1\1\1\1\1\1\1\1\1\1...">mrr_k2 = round(float(merged["mrr_k2"].dropna().mean()), 3)</span>` (`05~10` 7개 파일 55곳 동일)
  - `web/pre-mid/unit-06/08-controlled-experiment.html:723` — *"실제 인용에도 **2쪽과 3쪽이 모두** 포함되었습왔습니다. ... 그런데 `파싱 인용`의 `pages`는 두 문항 모두 한 쪽뿐입니다(`[1]`, `[3]`). 2쪽을 검색하고도 답변에는 적지 않았다는 뜻입니다."* (바로 위 L713 실행 결과에는 `pages: [2]`와 `pages: [3]`가 모두 출력되어 있음)
  - `web/pre-mid/unit-03/index.html:130` — `data-tip="... 하나의 \`Runnable\` 체인으로 이어."` / `web/pre-mid/unit-06/index.html:158` — `data-tip="... 동시에 적용해 실험."` (문장 어미 절단)

### D-5. [전반부 심각 결함 ②] 본문 서사와 `.output-note`가 통째로 증발한 '코드 셀 나열형' 강의 (`05-11`, `05-12`, `05-12b`, `03-13b`, `03-14b`, `02-04`)
- **해당 절:**
  - `web/pre-mid/unit-05/11-query-rewrite-and-retry.html` (785줄, **본문 서술 `<p>` `0개`!**)
  - `web/pre-mid/unit-05/12-abstain-node-and-full-crag.html` (729줄, 본문 서술 `<p>` `1개`, **`.output-note` `0/17개`**, `data-tip` `0개`, `callout-pitfall` `0개`)
  - `web/pre-mid/unit-05/12b-self-rag-and-adaptive-rag.html` (본문 서술 `<p>` `4개`, `data-tip` `0개`, 8개 연속 셀 무설명)
  - `web/pre-mid/unit-03/14b-multimodal-vision-pdf-table-chart-rag.html` (1,152줄, 30개 출력 대비 본문 `<p>` `6개`, 본문 형광펜 `0개`, 11개 연속 셀 무설명)
  - `web/pre-mid/unit-03/13b-hybrid-search-bm25-and-rrf.html` (23개 출력 대비 본문 형광펜 `0개`, `data-tip` `2개`)
  - `web/pre-mid/unit-02/04-prompt-5-elements.html` (**`CLAUDE.md` 모범 레퍼런스 1호**이나 794줄 전체에 **4색 형광펜 `0개`**, **`.output-note` `0/24개`**, **`callout-pitfall` `0개`**)
- **근거 인용:**
  - `web/pre-mid/unit-05/11-query-rewrite-and-retry.html:44-53` — `<h2 id="sec-1">1. 질의 재작성과 재검색에서 자주 터지는 2가지 함정</h2><div class="table-wrap">...</div><h2 id="sec-2">2. 환경 준비와 중복 제거 병합 리듀서 점검</h2><div class="code-block">` (절 도입·셀 도입 `<p>`가 단 한 줄도 없이 표와 코드 블록만 연속 배치)
  - `web/pre-mid/unit-05/12-abstain-node-and-full-crag.html:52-55, 558-590` — 17개 코드 셀과 실행 출력 사이에 설명 문단과 `.output-note`가 전무함
  - `web/pre-mid/unit-02/04-prompt-5-elements.html:25-27, 179-191` — `.lesson-lead`부터 형광펜 없이 `<strong>`만 사용하며, 1~8절을 전용 인터랙티브 카드(`.prompt-choice`)로 구성하고 24개 출력 모두 `.output-note`가 없음

### D-6. [한 파일 내 이중 성우(Dual-Voice) 접합 흔적] 원저자 서사 위에 덧댄 건조한 단문 패치 및 기계 치환 흔적
- **해당 절:** `05-07c`, `05-07b`, `04-05`, `05-01`, `06-01`, `09-01/01b/01c`, `15-12`, `15-ui-06/ui-09`
- **진단:** 기존 Gemini 서사 문단 바로 위나 아래에 **형광펜 없는 20~50자 단문 지시체(`"~부터 따라가 보세요. ~두 건입니다. ~세 건입니다."`, `"먼저 ~를 확인하세요. ~를 등록합니다."`)**를 사후 패치로 끼워 넣어 한 절 안에서 화자의 목소리가 급변한다.
- **근거 인용:**
  - `web/pre-mid/unit-05/07c-langgraph-streaming-modes-and-events.html:45 vs 47` — L45 *"02강에서 본 `updates`부터 따라가 보세요. 검색이 docs, 요약이 answer를 반환해 두 건입니다. `values`에는 입력도 있어 세 건입니다."* (극단적 단문 패치) ↔ 바로 아래 L47 *"LangGraph는 실행 중 바깥으로 내보내는 스트림 채널 중 원하는 것만 골라 구독할 수 있습니다..."* (원저자 서사체)
  - `web/pre-mid/unit-05/07b-functional-api-entrypoint-and-task.html:309, 323` — *"<code>실행 횟수 확인</code>로 검증합니다."* / *"<code>실행 횟수 확인</code>를 통과했습니다."* (`assert` 일괄 문자열 치환 후 조사 미교정)
  - `web/pre-mid/unit-04/05-python-async-for-llm.html:69 vs 71` & `web/pre-mid/unit-06/01-langsmith-setup-and-first-trace.html:35 vs 37` — 무강조 단문 요약 패치 문단 바로 아래에 기존 3문장 서사 문단이 나란히 붙어 내용 일부가 중복됨
  - `web/post-mid/unit-09/01-gev-verification-and-typesafe-contracts.html:31-42` (`01b:40`, `01c:31` 동일) — `callout-primer`에 비유 대신 `💡 학습 목표와 사전 지식` 개조식 목록을 넣고 매 절마다 `🔑 한 줄 비유` + `⚠️ 자주 하는 실수` 박스를 고정 배치해 같은 단원의 `09-03~07`과 문체·구조가 이원화됨
  - `web/post-mid/unit-15/12-daypilot-react-frontend-and-browser-e2e.html:219 vs 230` — L219 *"최종 프로젝트에서 화면과 사용자용 백엔드는 풀스택반이 담당합니다... 화면 기술 선택이나 UI 구현은 LLM반 제출 항목에서 제외합니다."* 바로 아래 L230 표에서는 *"<span class="hl-green"><strong>프론트 비전공 팀 1순위 추천!</strong></span> 핵심 AI 에이전트와 평가 완성도에 시간을 몰아주고 싶을 때"*라고 상충하는 구판 권유 문구가 공존
  - `web/post-mid/unit-15/ui-09-frontend-scope-and-project-boilerplate-guide.html:25-26` — `<p class="lesson-lead">`보다 위쪽에 *"첫 계산에서는 총 248시간을 그대로 두고... MP-13에서 확인한 고객사 수 조회 결과와 이 선택 실습은 별도로 기록합니다."*라는 맥락 없는 운영 메모 문단이 삽입됨

### D-7. [렌더링·스타일시트·과장어·구 번호 잔존 결함]
- **ANSI 이스케이프 노출 (`Unit 07` 전 강의 + `03-01`):** `web/post-mid/unit-07/01-function-calling-and-tool-loop.html:317` 등 `unit-07/01~07` 7개 강의 전체와 `web/pre-mid/unit-03/01-langchain-models-and-messages.html:400`의 `.nb-output-pre`에 `================================\x1b[1m Human Message \x1b[0m=================================` 원시 제어문자가 그대로 노출됨.
- **미정의 CSS 클래스 및 HTML 태그 교차 오류:**
  - `web/post-mid/unit-07/index.html:161-170`, `unit-08/index.html:148-157`, `unit-09/index.html:91-100` — `style.css`에 없는 `.io-card` / `.io-card-head` 사용(`.io-panel` / `.io-panel-header` 오기).
  - `web/post-mid/unit-13/01-pgvector-migration-and-chroma-comparison.html:61-62`, `03a:56,229` — `style.css`에 없는 `.callout-tip` / `.callout-info` 사용.
  - `web/post-mid/unit-13/index.html:248-255` — `<p><small>...</p><details>...</small></p></details>` 태그 교차 파손; `web/post-mid/unit-14/index.html:89` — `.code-block-header` 누락.
- **지양 과장어 `"원천 차단"` 집중 출현:** `web/post-mid/unit-08/01:87`, `08/06:54`, `08/09:215,394,449`, `10/04:194,195`, `15/05:156,671`, `15/10:79`, `15/11:236`, `15/index:253,335` (및 전반부 `03/05b:570`, `04/06b:503`, `04/index:360`, `05/04:974`, `05/05:954`).
- **개편 전 구 단원 번호 및 편집 약어 잔존:**
  - `web/post-mid/unit-13/index.html:64` (`"그림 9-0. Unit 13 서비스 구조도"`), `unit-14/index.html:53` (`"그림 10-0"`), `unit-15/index.html:158,177` (`"그림 12-0A/B"`), `unit-15/01:105` (`"그림 12-1"`), `unit-15/06:52` (`"그림 12-6"` vs `15-11:51` `"그림 15-11"`).
  - `web/post-mid/unit-11/index.html:192-201` (`"01강 C9"`, `"(04강 C3)"` 등 편집용 셀 약어 노출), `web/post-mid/unit-14/index.html:109` (`"집필·실습에서 검증하는 핵심 엔지니어링 포인트"`).

---

## (e) 우선순위가 붙은 개선 방향 ("어디를 어떤 방향으로" — 실제 수정 미수행)

### P0. 즉시 수리해야 하는 렌더링·실습 기능 파손 (독자 신뢰 저하 직결)
1. **`web/pre-mid/unit-06/05, 06, 06b, 07, 08, 09, 10` (7편 55개 `data-tip`) + `unit-03/index.html:130-135` · `unit-06/index.html:158`:** `\1\1\1...`로 깨진 55개 `data-tip`과 어미가 잘린 2개 `data-tip`을 해당 코드 줄의 실제 역할을 설명하는 정상 한국어 해설 문장으로 복원하고, `06-08:723`의 `"포함되었습왔습니다"` 오타와 실행 결과(`pages: [2], [3]`)에 어긋나는 구판 해설 문장을 현재 출력 기준으로 바로잡는 방향.
2. **`web/post-mid/unit-13/mp13-sales-text2sql-and-fastapi-sse-console.html:83` 및 `web/post-mid/unit-14/01~06` 하단 백지 훈련:** `mp13` 학생용 1단계 셀에서 노출된 정답을 `# TODO` 빈칸으로 되돌리고 강사 코드에 `data-tip` 3개를 보강하며, `unit-14/01~06`의 평문 `<h2 id="sec-blank-drill">` 정답 노출 구간을 표준 `.callout-blank-drill` + `<details class="blank-solution">` 접기 구조로 감싸는 방향.
3. **`web/post-mid/unit-07/01~07` + `web/pre-mid/unit-03/01:400` + `web/post-mid/unit-13/05:265-324`:** `.nb-output-pre`에 노출된 원시 ANSI 제어문자(`\x1b[1m`)를 제거(또는 ANSI→텍스트 정제)하고, `13-05`의 비동기 루프 종료 시 발생하는 60줄 `RuntimeError: Event loop is closed` 트레이스백 출력을 정상 정리된 실행 로그로 교체하는 방향.
4. **미정의 CSS 클래스 및 태그 파손 교정:** `unit-07~09/index.html`의 `.io-card`/`.io-card-head`를 표준 `.io-panel`/`.io-panel-header`로, `unit-13/01~04, 03a`의 `.callout-tip`/`.callout-info` 및 `<p align="center">`를 표준 `.callout-key`/`.callout-primer`와 `<figure class="diagram-card">`로 맞추고, `unit-13/index.html:248-255` 교차 태그와 `unit-14/06:57-85` 분리된 `<ol>` 번호를 정돈하는 방향.

### P1. 단일 저자 단행본 호흡 복원을 위한 구조·시각 밀도 평준화 (가장 체감 효과가 큰 구간)
1. **`web/post-mid/unit-13/01, 02, 03, 03a, 04` (노트북 자동 변환기 골격 5편) 리모델링:** `<h4>셀 N · ...</h4>` 중복 소제목과 난수 ID(`sec-1-585`), 한 줄 인라인 `🔑 한 줄 비유 ... ⚠️ 자주 하는 실수`를 걷어내고 `Unit 07~10`·`12`와 동일한 수제 단행본 골격(절 도입 2~3문장 서사 + 셀 앞 1문장 맥락 안내 + 핵심 줄 `data-tip` 6~10개 + 주요 출력 뒤 `.output-note` + 절 말미 `.callout-pitfall` 및 하단 `.callout-blank-drill`)으로 통일하는 방향(후반 `13-04b~07`에도 `data-tip`과 `.callout-pitfall` 보강).
2. **`web/post-mid/unit-11/01~07` (7편 전량) 서사 리드 및 출력 해설 복원:** 상단의 요약형 `이번 수업의 4가지 핵심 포인트`를 표준 3문장 `<p class="lesson-lead">`(파일 원장 한계 공감 → 관계형 DB·트랜잭션 원리 형광펜 대조 → 실습 청유)로 전환하고, 각 실행 결과 뒤에 숫자와 제약 이름을 짚어 주는 `.output-note`와 강의 말미 `.callout-blank-drill`을 추가하며, 매 절마다 기계적으로 반복되는 1줄 비유·실수 박스를 핵심 지점으로 압축하는 방향.
3. **`web/post-mid/unit-14/01~11` (11편 전량) `data-tip` 장착 및 코드 헤더·후반 압축 절 보강:** 전 강의 `0개`인 `data-tip`을 핵심 설정·명령 줄마다 6~8개씩 보강하고, `.code-block-header`에 복붙된 긴 구어체 주석 문장을 명사구 제목(`Python · .env.example 민감 키 마스킹 확인 (셀 4)`)으로 다듬으며, 본문 서술 단락에 상단 색상 범례와 호응하는 4색 형광펜을 배치하고 250줄대로 축약된 `14-08~11`에 도입 서사와 `.output-note`·백지 훈련을 보충하는 방향.
4. **전반부 서사 증발 절(`unit-05/11, 12, 12b` 및 `unit-03/13b, 14b`)과 `unit-02/04` 시각 밀도 보강:** 연속된 코드 셀 사이에 "왜 이 노드를 조립하는지 → 출력에서 무엇을 확인했는지"를 잇는 1~2문장 브리지 서사와 `.output-note`, `data-tip`(`Unit 05` 전반 포함)을 채우고, `CLAUDE.md` 모범 1호인 `unit-02/04`에도 `.lesson-lead`·본문 4색 형광펜과 `.output-note`·`.callout-pitfall`을 보강해 모범 기준과 실제 파일의 괴리를 없애는 방향.

### P2. 한 파일 내 이중 문체(Dual-Voice) 봉합 및 편집 메타·과장 표현 정화
1. **덧댄 단문 패치와 본문 서사 통합 (`04-05`, `05-01`, `05-07b`, `05-07c`, `06-01`, `09-01/01b/01c`, `15-12`, `15-ui-06~09`):** `05-07c:45`, `04-05:69`, `06-01:35` 등 원저자 문단 위에 덧붙여진 무강조 단문 토막 패치를 아래 서사 문단과 한 호흡으로 녹여 합치고, `05-07b:309,323`의 기계 치환 조사 오류(`실행 횟수 확인로/를`)를 자연스러운 한국어 문장으로 다듬으며, `09-01/01b/01c`의 콜아웃 배치를 `09-03~07` 표준과 맞추는 방향.
2. **분반·폴더 번호·생략 사정 등 편집 메타 발언 격리 (`Unit 13, 14, 15`, `04-06b`, `06-06b`):** 본문 서사 한가운데서 흐름을 깨는 운영 안내(`"풀스택반이 맡으므로 정규 수업에서 뺐습니다"`, `"폴더 번호는 강의 번호와 다르니..."`, `"완성본은 2·4·6번째 셀을..."`, `"집필·실습에서..."`, `"01강 C9"`)를 상단 `.lesson-setup` 보조 안내 한 곳으로 모으거나 독자 관점의 서술로 바꾸고, `15-12:219`와 `:230`의 상충 문구를 정리하며, `Unit 13~15`의 구 단원 그림 번호(`그림 9-0`, `10-0`, `12-1`, `12-6`)를 현재 단원 번호(`13-*`, `14-*`, `15-*`)로 맞추는 방향.
3. **금칙 과장어 `"원천 차단"` 등 정밀 기술 서술로 치환 (전반 5건 + 후반 13건):** `unit-08/01, 06, 09`, `10-04`, `15-05, 10, 11, index` 등의 `"원천 차단"`, `"완벽 구현"`, `"무력화"`를 `CLAUDE.md` 원칙에 맞게 `"도구 목록에서 제외해 호출 경로를 차단"`, `"정규식 패턴과 일치하는 지시문을 마스킹"`, `"고정 경로만 읽도록 제한"` 등 **실제 방어 범위가 드러나는 정확한 공학 표현**으로 바꾸는 방향.

### P3. 전권 단일 저자 인상을 완성하는 마이크로 스타일 통일 (용어·콜아웃·주석·가이드 동기화)
1. **전·후반 핵심 용어 첫 등장 병기 및 주력 어휘 통일:** `문맥`(전반) ↔ `컨텍스트`(후반), `안전장치`(전반) ↔ `가드레일`(후반), `실행 기록` ↔ `Trace`, `검색기` ↔ `Retriever`, `스레드` ↔ `대화방/채팅방`에 대해 단원 첫 등장 시 `문맥(Context)` / `가드레일(Guardrail, 안전장치)`로 1회 명시적 다리를 놓은 뒤 한 파일·한 단원 안에서는 단일 주력 용어로 고정하고, `Unit 01` 말미(`11b`)에서 `Unit 02`의 한영 병기·주석 포함 코드 스타일로 넘어가는 짧은 전환 안내를 두는 방향.
2. **콜아웃 제목·`.output-note` 접두어·코드 주석 규약 표준화:**
   - `callout-pitfall` 제목을 `⚠️ 자주 하는 실수`(또는 `⚠️ 초보자 단골 실수`) 하나로 통일하고 `Unit 11` 등의 누락된 `<div class="callout-title">` 태그 26건을 복원.
   - `.output-note` 접두어를 `<strong>🔍 출력 결과 읽기:</strong>`(또는 `<strong>🔍 결과 읽기:</strong>`) 단일 형식으로 통일(`Unit 14`의 `<p class="output-note">`도 `<div class="output-note">`로 통일).
   - 코드 `#` 주석 말투를 `Unit 01`(무주석) · `Unit 05~06`(마침표 없는 `~합니다`) · `Unit 07~10`(`~해요`) · `Unit 15 ui-*`(100% 명사형) 사이의 편차를 줄여 **"블록 상단 설명 주석은 `~합니다.`(또는 친근한 강조 시 `~해요.`), 인라인 꼬리 주석은 간결한 명사구"**로 정돈.
3. **`docs/claude-handoff-gemini-style-guide.md:63`과 `web/assets/js/app.js:523-528` 규약 일치화:** 현재 `app.js` 팝오버 렌더러(`formatTipBodyHtml`)는 `data-tip` 안의 `` `코드` ``와 `**강조**`를 정상 HTML(`<code>`, `<strong>`)로 변환하고 있으므로, 스타일 가이드 문서를 실제 렌더러 동작에 맞춰 갱신(또는 평문/마크다운 중 하나로 단일화)하여 향후 `Unit 06`과 같은 잘못된 정규식 일괄 치환 사고가 재발하지 않도록 예방하는 방향.
