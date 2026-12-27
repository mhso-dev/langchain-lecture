# Claude 인수인계 가이드 — Gemini 단행본 교재 스타일 일관성 & 편집 표준 바이블

> **문서 목적**: Gemini Carbon 사용량 한도 제약으로 인해, 본 저장소(**한경 × 토스뱅크 LLM·에이전트 과정 교재**)의 **교재 수정·후속 편집·단일 편집자(Single-Writer) 역할**을 **Claude (`Claude Opus 5.6` / `Claude Code`)**가 이어받아 수행할 때 **기존 Gemini 4 Carbon / Neon 집필본과 100% 동일한 문체·코드 호흡·HTML DOM·슬라이드 규격**을 유지하기 위한 공식 인수인계 문서입니다.

---

## 0. 작업 시작 전 필독 3대 문서 & 모범 레퍼런스 파일

어떤 강의(웹 HTML · 노트북 · 학생본 · 슬라이드 JSON)를 수정하기 전이든 먼저 아래 문서와 모범 원고 1~2편을 읽어 **문체와 코드 호흡을 캘리브레이션**한 뒤 편집을 시작하세요.

### 필독 규격 문서
1. **본 문서**: `docs/claude-handoff-gemini-style-guide.md`
2. **레퍼런스 코드 난이도 DNA (`G1~G8`)**: `.agents/skills/textbook-review-workflow/references/reference-difficulty-dna.md`
3. **워크플로우 & 저장소 불변 규칙**: `.agents/skills/textbook-review-workflow/SKILL.md` 및 `references/role-prompts-and-repo-rules.md`
4. **HTML DOM 기본 규격**: `docs/html-authoring-guide.md` (단, 과거 `gpt-4o-mini` 표기보다 본 문서 §3의 최신 `gpt-6-luna` + `G1~G8` 규칙이 우선합니다)

### 톤앤매너 기준점(Gold-Standard) 모범 원고 5선
수정이 맡겨진 단원과 가장 가까운 모범 파일을 먼저 열어 문단 호흡, 하이라이트 밀도, 코드 주석, `.nb-output`·`.output-note` 형식을 그대로 복제하세요.
- **전반부 OpenAI Responses API 표준**: `web/pre-mid/unit-02/04-prompt-5-elements.html` ↔ `notebooks/unit-02/04_prompt_5_elements.ipynb`
- **전반부 LangGraph 상태·루프 표준**: `web/pre-mid/unit-05/05-loops-and-termination.html` ↔ `notebooks/unit-05/05_loops_and_termination.ipynb`
- **후반부 에이전트·도구 표준**: `web/post-mid/unit-07/01-function-calling-and-tool-loop.html` ↔ `notebooks/unit-07/01_function_calling_and_tool_loop.ipynb` (`docs/slides-spec/post-mid/unit-07/01-function-calling-and-tool-loop.json`)
- **후반부 멀티에이전트 표준**: `web/post-mid/unit-09/03-subagent-delegation-and-context-isolation.html` ↔ `notebooks/unit-09/03_subagent_delegation_and_context_isolation.ipynb`
- **후반부 백엔드·운영 표준**: `web/post-mid/unit-13/05-session-auth-and-thread-ownership-guard.html` ↔ `notebooks/unit-13/05_session_auth_and_thread_ownership_guard.ipynb`

---

## 1. 현재 교재 기준선 완료 현황 (2026-12-24 기준 — 전 단원 100% 개편·검수·검증 완료)

파이썬·Git 기초(`Unit 00 ~ Unit 01`) 이후 **`Unit 02 ~ Unit 15` 전 단원(총 158편 = 전반부 `Unit 02~06` 86편 + 후반부 에이전트 `Unit 07~10` 32편 + 후반부 실서비스 `Unit 11~14` 36편 + `Unit 15` 선택 UI `ui_06~ui_09` 4편)**에 대해 아래 다중 모델 표준 파이프라인이 **100% 완료**되어 단일 기준선(Baseline)으로 통일되었습니다:

1. **Wave 1 (`Unit 07 ~ Unit 10`, 에이전트 트랙 32강)**:
   - Gemini 단일 집필 개편 → `GPT-6.3 Astra` + `Claude Opus 5.6` 전수 교차 검수 → Gemini 단일 편집자 반영 → 실모델(`OPENAI_API_KEY`) 실행 및 `--strict` 검증 완료 (`97fd188f`).
2. **Wave 2 (`Unit 02 ~ Unit 06` 86강 + `Unit 11 ~ Unit 15` 40강 = 126강)**:
   - 20개 파일 격리 샤드 Gemini 개편 → 전 단원 `GPT-6.3 Astra`(`--effort high`) + `Claude Opus 5.6` 양면 전수 교차 검수 → 12개 Gemini 단일 편집(Single-Writer) 샤드 피드백 전량 반영 → 실모델(`OPENAI_API_KEY`) 및 실 PostgreSQL(`hk-toss-pgvector`, `127.0.0.1:15432`) 실행·4면 1:1 동기화 및 전역 `--strict` 검증 게이트 통과 완료.

### 후속 유지보수·부분 수정 시 Claude 운영 수칙
- 앞으로 새로운 수정 요청(특정 강의 예제 교체, 오탈자·문장 다듬기, 신규 심화 절 추가, API 버전 대응 등)을 Claude로 진행할 때는 **이 문서 §2~§5와 루트 `CLAUDE.md`를 그대로 적용**하여, 기존 Gemini 집필 구간과 새로 수정한 구간 사이에 **문체·하이라이트·코드 주석·셀 길이 차이가 전혀 느껴지지 않도록** 유지하세요.
- 특히 `Unit 12`의 `notebooks/unit-12/05b_gepa_reflective_prompt_optimization.ipynb`를 수정할 때는 마지막 JSON 출력(`data["application/json"]`)의 최상위 10개 키(`meta, policy_text, seed, best_candidate, candidates, val_aggregate_scores, iteration_log, val_comparison, holdout_comparison, decision`)를 Streamlit Studio 앱(`apps/unit-11/01_multiturn_sim_and_gepa_studio.py`)이 직접 읽으므로 반드시 보존하세요.

---

## 2. Gemini 단행본 문체 & 서술 스타일 수칙 (Claude 작업 시 핵심 주의점)

Claude가 원고를 수정할 때 가장 흔히 발생하는 이질감은 **① 개조식 불릿 요약화, ② 차갑고 건조한 매뉴얼 어조, ③ 영문 기술 문서 직역투, ④ 엣지 케이스 방어를 위한 본문 코드 비대화**입니다. 아래 대조표를 항상 의식하며 기존 Gemini 단행본의 호흡을 지켜 주세요.

| 구분 | ❌ 피해야 할 스타일 (이질감 발생 원인) | ✅ 유지해야 할 Gemini 단행본 표준 스타일 |
| :--- | :--- | :--- |
| **문단 호흡** | 짧은 명사형 불릿(`- 스키마 정의`, `- 루프 실행`)만 나열하고 바로 코드 제시 | 강사가 옆에서 짚어 주듯 **2~4문장의 완결된 한국어 서사 문단(`~합니다` 정중체)**으로 *"왜 앞 방법만으로는 막히는지 → 이번 절에서 무엇을 눈으로 확인할지"*를 자연스럽게 연결 |
| **도입 방식** | 추상적 정의부터 선언 (*"Function Calling은 JSON 스키마 기반 외부 실행 인터페이스다."*) | **흔한 오해 깨기 + 일상 비유**부터 시작 (*"클라우드 모델이 내 노트북의 파이썬 함수를 직접 실행한다고 오해하기 쉽지만, 실제로는 책방 카운터 매니저(LLM)가 주문표만 적고 스태프(Python)가 서가를 다녀오는 구조입니다."*) |
| **코드 주석 어조** | 영문 주석, 코드 동어반복(`# model을 invoke한다`), 혹은 무주석 압축 코드 | 첫 줄 한글 주석(정의 셀은 `# ---` 3줄 배너) + **한글 주석 비율 25~30% 이상**. `import` 위에는 역할 1줄, 핵심 인자 옆에는 부드러운 한국어 꼬리 주석(`~해요` 또는 명쾌한 이유 설명) |
| **수치·확신 표현** | `"100% 완벽 차단"`, `"원천 봉쇄"`, `"절대 불가능"`, `"결정론적으로 보장"` | **실제 실험 관찰 범위로 정직하게 한정**: `"규칙에 맞는 전화번호를 기록 전에 가립니다"`, `"이번 19개 문단 실험에서는 Top-3가 일치했습니다"` |
| **편집 흔적** | `"이전 52줄 단일 셀을 쪼개어..."`, `"복잡한 assert 대신..."` 같은 리팩터링 메타 발언 노출 | 학습자는 이전 판본을 모르므로 **편집·개편 이력 문장은 본문에 절대 쓰지 않음** |
| **출력 뒤 마무리** | `.nb-output`만 붙이고 아무 설명 없이 다음 `<h2>`로 점프 | 숫자의 변화, 상태 전이, 에러 원인, 토큰 차이 등 눈여겨볼 지점이 있으면 바로 아래 **`<div class="output-note"><strong>🔍 출력 결과 읽기:</strong> ...</div>`**로 저장된 실제 숫자와 정확히 맞춰 짚어 줌 |

### 웹 HTML 4색 형광펜 하이라이트 의미 규칙 (본문 필수 유지)
웹 교재(`web/.../*.html`) 본문 문단을 작성·수정할 때는 아래 4가지 하이라이트 클래스를 의미에 맞게 고르게 사용하세요:
- `<mark class="hl-yellow">핵심 개념 정의 · 아키텍처 전환점</mark>` (노란 형광펜)
- `<span class="hl-blue"><code>핵심 API · 함수 · 클래스 · 파라미터</code></span>` (파란 강조)
- `<span class="hl-green">실무 설계 기준 · 운영 판단 원칙</span>` (초록 강조)
- `<span class="hl-red">초보자 단골 실수 · 보안/비용 주의점</span>` (빨간 강조)
- 코드 블록(`<pre><code>`) 내부 핵심 줄 강조: `<span class="code-hl" data-tip="친절한 한 줄 툴팁 설명">코드</span>`
  - ⚠️ **필수 주의 1**: 들여쓰기 공백(스페이스 4칸 등)은 반드시 `<span class="code-hl">` 태그 **바깥(앞)**에 두어야 코드 정렬이 깨지지 않습니다!
  - ⚠️ **필수 주의 2**: `data-tip="..."` 속성 안에는 `**굵게**` 같은 마크다운 기호를 넣지 말고 순수 평문 한국어로만 적으세요(화면에 별표가 그대로 노출됩니다). 본문에서도 `**텍스트**` 대신 반드시 `<strong>텍스트</strong>`를 사용하세요.

### 2-2. "제미나이가 썼는지 클로드가 썼는지 모르게" 만드는 현미경 단위 복제 템플릿

Claude가 기존 원고 사이에 새 절·문단·코드 셀을 끼워 넣을 때 **이질감이 0%가 되도록**, 실제 완성 원고(`Unit 07-01`, `Unit 05-05`)에서 추출한 **정확한 문장 리듬과 HTML/Python 스니펫 패턴**을 그대로 복제해 사용하세요.

#### ① 본문 도입 문단 공식 (`오해/한계 공감 → 실제로는(4색 형광펜) → 청유형 전환`)
- **❌ Claude 특유의 단문 끊어치기 (금지)**:
  ```html
  <p>모델은 파이썬 함수를 직접 실행하지 않습니다. 호출 요청만 반환합니다. 호스트 코드가 함수를 실행하고 ToolMessage를 돌려줍니다. 아래에서 확인합니다.</p>
  ```
- **✅ Gemini 단행본 표준 문단 (그대로 계승)**:
  ```html
  <p>
    에이전트를 처음 배울 때 가장 흔한 오해가 <em>“클라우드에 있는 OpenAI 모델이 내 노트북 안의 파이썬 함수를 직접 실행한다”</em>는 생각입니다.
    실제로는 모델이 <mark class="hl-yellow">어떤 도구를 어떤 인자로 불러 달라는 요청서(<code>AIMessage.tool_calls</code>)</mark>만 제안하고,
    실제 함수 실행은 우리 파이썬 코드가 맡아 <span class="hl-blue"><code>ToolMessage(tool_call_id=...)</code></span>로 돌려줍니다.
    간단한 도서 재고·날씨 조회 도구로 이 왕복 규칙을 처음부터 눈으로 확인해 봅시다!
  </p>
  ```

#### ② 코드 블록 + `data-tip` + `.nb-output` + `.output-note` 표준 세트
```html
<div class="code-block-header"><span>Python · 도서 재고 조회와 날씨 조회 연습용 도구 정의 (셀 3)</span></div>
<pre><code># ---------------------------------------------------
# 공용 연습용 도구 2종 정의 (도서 재고 조회 · 날씨 조회)
# ---------------------------------------------------
# 일반 파이썬 함수를 LLM용 도구로 변환하는 데코레이터입니다.
from langchain_core.tools import tool


# 도서 2종의 재고를 문자열 하나로 돌려주는 간단한 도구예요.
<span class="code-hl" data-tip="파이썬 함수의 이름·타입 힌트·독스트링을 읽어 LLM용 도구 스키마로 자동 변환합니다.">@tool</span>
def get_book_stock(book_code: str) -&gt; str:
    &quot;&quot;&quot;도서 코드(BK-101, BK-202)의 현재 재고 권수를 조회합니다.&quot;&quot;&quot;
    stock = {&quot;BK-101&quot;: 4, &quot;BK-202&quot;: 0}  # 도서 2종 미니 재고 사전
    qty = stock.get(book_code.strip().upper())
    return f&quot;{book_code}: 미등록&quot; if qty is None else f&quot;{book_code}: 재고 {qty}권&quot;</code></pre>
<div class="nb-output">
  <div class="nb-output-header"><span>▶ 노트북 실행 결과 (셀 4 · stdout)</span></div>
  <pre class="nb-output-pre"><code>[도구 1 이름/설명]: get_book_stock -&gt; 도서 코드(BK-101, BK-202)의 현재 재고 권수를 조회합니다.
[도구 1 필수 인자]: ['book_code']
</code></pre>
</div>
<div class="output-note">
  <strong>🔍 출력 결과 읽기:</strong> 파이썬 타입 힌트 <code>book_code: str</code>가 JSON Schema의 필수 문자열 인자(<code>required: ['book_code']</code>)로 자동 번역되었습니다. 독스트링 문장이 곧 모델이 도구를 고를 때 읽는 설명서가 되므로, <span class="hl-green">언제 어떤 형식의 인자를 넣어야 하는지 첫 문장에 또렷이 적어 주는 습관</span>이 중요합니다.
</div>
```

#### ③ 학생용 노트북(`notebooks-student/`) 안내형 `# TODO` 표준 틀
```python
# ---------------------------------------------------
# [실습] 도구를 바인딩한 모델에 재고 질문 보내기
# ---------------------------------------------------
# 앞 셀(1절 셀 3)에서 만든 get_book_stock 도구를 모델에 연결해 호출해 봅니다.
book_question = "도서 BK-101 지금 재고가 몇 권 있나요?"

# TODO 1: model.bind_tools([...])로 get_book_stock을 연결한 뒤 book_question을 invoke하세요.
#   - 힌트: 바로 위 '인사말 vs 재고 질문 비교' 셀의 bind_tools([get_book_stock]) 패턴을 참고하세요.
stock_ai_msg = None

# 미완성 상태에서 뒤 코드가 에러로 멈추지 않도록 안내하는 보호 분기입니다.
if stock_ai_msg is None:
    print("위 TODO 1의 bind_tools()와 invoke() 한 줄을 먼저 완성해 보세요.")
else:
    print("생성된 tool_calls:", stock_ai_msg.tool_calls)
# 예상 결과: [{'name': 'get_book_stock', 'args': {'book_code': 'BK-101'}, 'id': 'call_...'}]
```

---

## 3. 레퍼런스 코드 난이도 DNA (`G1 ~ G8`) & 기술 하드 룰

파이썬·Git 기초(`Unit 00~01`) 이후 **`Unit 02 ~ Unit 15` 전 단원**을 수정할 때 절대 어기면 안 되는 8대 코드 규칙입니다.

1. **`G1` 도메인 무게 0 (장난감 예제 우선)**:
   - 새 API를 처음 배우는 앞 절에서는 배경 설명이 필요 없는 **3~5줄 단일 반환 공용 도구**(`get_weather`, `get_book_stock`, `add_memo`, `calculate` 등)와 일상 문장(20~35자)을 사용합니다.
   - 프레시마켓(`P100/B200`, 해동 예외, 소유권 검증 등) 복합 실무 시나리오는 **강의 마지막 `실전 적용` 1절(새 규칙 1개 이하)**과 **미니 프로젝트(`MP-*`)**에만 둡니다.
2. **`G2` 평평한 셀 호흡 (≤30줄 · ≤88자 · 한글 주석 ≥25~30%)**:
   - **정의 셀과 실행 셀을 분리**하고 한 셀에는 새 개념 1개만 담습니다.
   - 본문 코드 셀은 **30줄 이하**(감사기 하드 상한 **50줄 미만**), 한 줄 길이는 **88자 이하**(100자 초과 0줄)로 유지합니다.
   - 모든 코드 셀 첫 줄은 한글 주석이며, 최상위 `def` / `class` / 에이전트 생성 셀 상단에는 반드시 아래 **3줄 한글 배너**를 답니다:
     ```python
     # ---------------------------------------------------
     # 공용 연습용 도구 2종 정의 (도서 재고 조회 · 날씨 조회)
     # ---------------------------------------------------
     ```
3. **`G3` 원형 API 정면 노출 & 본문 금지 기교**:
   - `@tool`, 미들웨어 데코레이터, `StateGraph`, `Command(resume={"decisions": [...]})` 같은 프레임워크 원형 문법을 커스텀 헬퍼로 가리지 않고 직접 노출합니다.
   - **본문 절대 금지**: `ChatOpenAI._generate` 장애 주입 상속, 전후방탐색(`(?<!...)`) 정규식 채점기, `sys.addaudithook`, 셀 내부 50~100줄 서버/SQL DDL 문자열 내장, 헤드리스 Streamlit `AppTest`, YAML 메타 린터, `copy.deepcopy` 변이 시험. (방어 로직은 `src/langchain_lecture/` 제공 모듈로, 회귀 검증은 `tests/`로 분리합니다.)
4. **`G4` No-Assert 원칙 — 채점하지 않고 눈으로 보여 준다**:
   - `Unit 02 ~ Unit 15` 완성본(`notebooks/`), 학생본(`notebooks-student/`), 웹 풀이(`<details class="blank-solution">`) 어디에도 **`assert`, `soft_check`, 폭 정렬 ASCII 성적표(`{x:<26s}` PASS/FAIL 표)를 넣지 않습니다.**
   - 유일한 예외: `14-07`(`07_pytest_api_and_agent_smoke_suite.ipynb`)에서 pytest 테스트 파일 작성법 자체를 가르치는 `def test_...(): assert ...` 내부만 허용(바깥 메타 채점 `assert`는 거기서도 금지). `Unit 15`의 pytest 발췌(`15-05`, `15-06`, `15-11`)는 예외가 아니므로 `assert` 줄을 싣지 않고, 실제로 실행한 결과 출력을 보여 준 뒤 해설합니다.
   - 대신 `print(...)`, `msg.pretty_print()`, `agent.stream(..., stream_mode="updates")`, 그리고 실행문 근처의 `# 예상 결과: ...` 주석으로 학습자가 결과를 직접 관찰하게 합니다.
5. **`G5` 100% `OPENAI_API_KEY` 실모델 & 실 DB 실행 (오프라인 대역 병행 절대 금지)**:
   - 본문에 `RuleChatModel`, `ScriptedChatModel`, `scripted(`, `force_mock=True`, `if not api_key:`, 암묵적 `EDU_MOCK` 폴백을 **절대 넣지 않습니다.** `GenericFakeChatModel`도 금지 대상이며, `09-02`, `10-03` 테스트 절, `12-05b` 어댑터 연결 확인 셀, `15-11`도 예외 없이 실모델로 실행합니다.
   - **단원별 표준 API·모델 규칙**:
     - `Unit 02`, `Unit 04` (OpenAI SDK 직접 호출): 반드시 **`Responses API` (`client.responses.create` / `client.responses.parse`)**를 유지합니다(`chat.completions` 사용 금지).
     - LangChain `gpt-6-luna`에서 `temperature=0`을 쓸 때는 **반드시 `reasoning_effort="none"`을 함께 전달**해야 합니다(누락 시 HTTP 400 에러 발생):
       ```python
       model = init_chat_model("openai:gpt-6-luna", reasoning_effort="none", temperature=0)
       # 또는 ChatOpenAI(model="gpt-6-luna", reasoning_effort="none", temperature=0)
       ```
     - MCP 단원(`Unit 07-06~07`, `Unit 08-01`, `MP-11`): `from fastmcp import FastMCP, Client` (`Client(Path(...))` 사용, `mcp.run(show_banner=False)`) + `from langchain.mcp import MCPAdapter` 스택을 유지합니다(구버전 `mcp.server.fastmcp` 금지).
     - PostgreSQL 단원(`Unit 11 ~ 14`): 로컬 Docker 컨테이너 `hk-toss-pgvector`(`127.0.0.1:15432`, `postgresql://llm_student:llm_pass_local@127.0.0.1:15432/tossbank_llm`)의 강의별 격리 스키마(`care_u11_01`, `care_u12_04`, `care_u13_01` 등)에서 실제 실행합니다.
6. **`G6 ~ G7` 노트북 마크다운 발판 & 학생용 노트북(`notebooks-student/`) 설계**:
   - 모든 학생용 노트북 코드 셀은 **`outputs: []`, `execution_count: null`** 클린 상태를 유지하고 Python 3.12 AST 파싱 에러가 0건이어야 합니다.
   - 맨 앞 기계적 `decide_case` 산수 워밍업 셀과 `# [강사 참고 풀이 예시]` 정답 유출을 절대 두지 않습니다.
   - 노트북당 **3~6개의 안내형 `# TODO`**를 절마다 고르게 분산하되, 함수 15~25줄을 통째로 비우지 말고 **함수 시그니처·반복문·파싱·출력 배관은 완성 제공한 채 오늘 배운 핵심 API 1~3줄만** 비웁니다.
   - **미완성 실행 안전 가드 필수**: 학생이 `# TODO`를 아직 채우지 않은 초기값(`None` 등) 상태로 뒤 셀을 실행했을 때 ① 유료 API가 빈 프롬프트로 호출되거나, ② HITL 미들웨어 없이 DB에 먼저 쓰거나, ③ `KeyError`/`IndexError`로 죽거나, ④ 우연히 `'✅ 정상'` / `'SHIP'` / `'100% 절감'`으로 출력되지 않도록 `if target is None: print("위 TODO N을 먼저 완성하세요.")` 보호 분기를 제공하세요.
   - `scripts/validate_student_notebooks.py`의 금지 보일러플레이트 문구는 절대 사용하지 않으며, 각 `TODO` 근처에 구체적 작성 힌트(참조할 앞 절/함수명)와 `# 예상 결과:` 관찰 포인트를 함께 둡니다.

---

## 4. 4면 동기화(`notebooks` ↔ `notebooks-student` ↔ `web` ↔ `slides-spec`) 및 불변 계약

교재 한 강의를 수정할 때는 항상 아래 **4개 파일**이 한 세트로 움직입니다:
1. 완성본 노트북: `notebooks/unit-XX/<slug>.ipynb` (실모델 `nbconvert --execute` 실행본)
2. 학생용 노트북: `notebooks-student/unit-XX/<slug>.ipynb` (`outputs: []` 클린 + 안내형 `# TODO`)
3. 웹 교재 HTML: `web/<pre-mid|post-mid>/unit-XX/<slug-kebab>.html`
4. 슬라이드 명세 JSON: `docs/slides-spec/<pre-mid|post-mid>/unit-XX/<slug-kebab>.json`

### 4-1. 절대 깨뜨리면 안 되는 보호 파일 & 시수 배지 불변식
1. **보호 대상 공유 파일 (사용자 명시 승인 없이 수정 금지)**:
   - `web/assets/css/style.css`, `web/assets/js/app.js`, `pyproject.toml`, `uv.lock`, `.env`
2. **600.0시간 시수·단원 배지 문자열 불변 (`scripts/check_schedule_budget.py`)**:
   - 웹 HTML 상단의 `<span class="badge badge-time">...</span>`, `<span class="badge badge-unit">...</span>` 텍스트와 슬라이드 JSON의 `"time_badge"`, `"unit_badge"` 값은 일차별 정확히 `8.0h`(전반 336.0h + 후반 264.0h = 총 600.0h) 예산 계산에 사용되므로 **`git show HEAD:<path>` 대비 1글자도 변경하지 마세요!**

### 4-2. 웹 HTML 동기화 세부 체크리스트 (`check_notebook_web_sync.py --strict`)
- **코드 1:1 일치**: 노트북 코드 셀의 한글 주석·배너·코드를 HTML `<pre><code>`에 동일하게 반영합니다(`html.escape` 처리 후 핵심 줄만 `<span class="code-hl" data-tip="...">` 감싸기, 앞 들여쓰기 공백은 `<span>` 바깥 유지!).
- **코드 블록 헤더 금칙어 주의**: 파이썬 코드 셀의 `<div class="code-block-header"><span>...</span></div>` 제목 안에 `env`, `sql`, `json`, `yaml`, `출력`, `output` 단어가 들어가면 동기화 감사기가 비파이썬 블록으로 분류해 누락 경고를 냅니다. 파이썬 셀 헤더는 `Python · 실습 환경 준비와 모델 초기화 (셀 1)`처럼 작성하세요.
- **실행 출력(`.nb-output-pre`) 및 해설(`.output-note`) 동시 갱신**:
  - 노트북을 재실행하면 stdout 출력뿐 아니라 **본문·`.output-note`·시뮬레이터·슬라이드 발표자 노트에 적힌 토큰 수, 지연 시간, 점수, 문항 번호도 반드시 방금 저장된 최신 출력 기준으로 함께 갱신**하세요! (출력 상자와 아래 해설 숫자가 다르면 학습자가 가장 크게 혼란스러워합니다.)
  - 터미널 ANSI 색상 제어문자(`\x1b[1m` 등)는 HTML `.nb-output-pre`에 들어가지 않게 제거하세요.
- **필수 DOM 구조**: `<div class="callout callout-primer">`, 4색 하이라이트, 그리고 `<main class="content-wrap">` **안쪽** 맨 끝의 `<footer class="lesson-footer" id="lesson-footer"></footer>`를 반드시 유지하세요.

### 4-3. 슬라이드 명세 JSON 체크리스트 (`validate_slides.py --strict`)
- 덱당 **8~18장**(권장 11~14장), 첫 슬라이드 `"kind": "cover"`, 마지막 슬라이드 `"kind": "summary"`.
- 정규 강의 덱에는 학생 실습 안내 슬라이드(`"kind": "todo"`, 반드시 `"todos": [...]` 배열 키 사용 — `"items"` 키만 쓰면 `EMPTY_TODOS` 에러 발생!)가 최소 1장 포함되어야 합니다.
- 모든 슬라이드의 `"speaker_notes"`는 마크다운 기호 제거 후 **50자 이상**(권장 70~140자)이어야 합니다(`SHORT_NOTES` 방지).
- `"kind": "code"` 슬라이드에서 `"code"`는 **22줄 이하**(`CODE_TOO_LONG` 방지), `"output"`은 **14줄 이하**(`OUTPUT_LONG` 경고 방지)로 핵심만 발췌하며, `"highlights"`의 각 `"match"` 문자열은 `"code"` 안에 정확히 포함되어야 하고 공개 함수·클래스 심볼은 대응 완성본 노트북에 실제 정의되어 있어야 합니다.
- 웹 HTML 본문에 삽입된 수업용 SVG(`../../assets/images/xxx.svg`)는 해당 슬라이드 JSON의 `"kind": "visual"` 슬라이드 `"svg": "assets/images/xxx.svg"`에 빠짐없이 매핑되어야 하며(`UNMAPPED_LESSON_SVG` 방지), 모든 슬라이드의 `"source_anchor"`(예: `"#sec-1"`)는 대응 웹 HTML에 실제 존재하는 `id`여야 합니다.

---

## 5. 로컬 실행 환경 및 검증 명령어 파이프라인

### 5-1. 완성본 노트북 실모델 실행
```bash
# 로컬 PostgreSQL(hk-toss-pgvector, 127.0.0.1:15432) 상태 확인 (Unit 11~14 실습 시)
docker ps --filter name=hk-toss-pgvector

# 완성본 노트북 실행 및 출력 저장 (.env의 OPENAI_API_KEY 자동 로드)
.venv/bin/jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=240 notebooks/unit-XX/파일명.ipynb
```

### 5-2. 단원별 수정 직후 즉시 검증 (단원 `unit-XX` 기준)
```bash
.venv/bin/python scripts/check_notebook_web_sync.py --unit unit-XX --strict
.venv/bin/python scripts/validate_slides.py --unit unit-XX --strict
.venv/bin/python scripts/validate_student_notebooks.py --strict
.venv/bin/python scripts/check_schedule_budget.py
```

### 5-3. 전체 수정 완료 후 전역 통합 빌드 & CI 배포 게이트
모든 단원 편집이 끝난 뒤 커밋·푸시 전에 아래 명령을 순서대로 통과시키세요:
```bash
# 1) lesson-setup 블록 동기화 및 전체 슬라이드 HTML 덱/허브 렌더링
.venv/bin/python scripts/sync_lesson_setup.py
.venv/bin/python scripts/render_slide_decks.py --all --build-hub
.venv/bin/python scripts/sync_lesson_setup.py --check

# 2) 슬라이드·노트북-웹·학생본·600.0h 시수 예산 전수 엄격 검증
.venv/bin/python scripts/validate_slides.py --all --strict
for u in $(seq -f "unit-%02g" 0 15); do .venv/bin/python scripts/check_notebook_web_sync.py --unit "$u" --strict; done
.venv/bin/python scripts/validate_student_notebooks.py --strict
.venv/bin/python scripts/check_schedule_budget.py

# 3) 코스 통계 갱신 (슬라이드 총장수·학생 TODO 총수가 바뀌면 README.md와 web/index.html의 하드코딩 수치도 갱신 후 --check 재확인!)
.venv/bin/python scripts/build_course_stats.py
.venv/bin/python scripts/build_course_stats.py --check

# 4) 학생 배포용 ZIP 번들 5종 재생성
.venv/bin/python scripts/build_download_bundles.py

# 5) 전체 pytest 회귀 스위트 및 배포 차단 게이트 검증
COURSE_POSTGRES_URI=postgresql://llm_student:llm_pass_local@127.0.0.1:15432/tossbank_llm CARE_API_SCHEMA=care_ci_test .venv/bin/pytest tests apps/daypilot/backend/tests -q
COURSE_POSTGRES_URI=postgresql://llm_student:llm_pass_local@127.0.0.1:15432/tossbank_llm .venv/bin/python scripts/run_deploy_gate.py --schema care_ci_gate
```
