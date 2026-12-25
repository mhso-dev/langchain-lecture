# findings-D — Unit 07 · 08 · 09 학생 체감 난이도 워크스루 (읽기 전용 감사)

관점: 파이썬 기초는 있으나 LLM·에이전트 개발은 처음인 수강생이 순서대로 따라간다고 가정.
표기: HTML은 `파일:줄`, 노트북은 `[n]` = **0부터 세는 셀 인덱스**. 웹 경로는 `web/post-mid/` 기준.

---

## 0. 읽은 파일 목록과 미확인 범위

### Unit 07
- 웹(정독 5): `unit-07/index.html`, `01-function-calling-and-tool-loop.html`, `04-middleware-lifecycle-and-prebuilt.html`, `06-mcp-architecture-and-fastmcp-server.html`, `07-commercial-mcp-servers-with-langgraph.html`
- 학생본(정독 3): `00_python_bridge.ipynb`, `01_function_calling_and_tool_loop.ipynb`, `06_mcp_architecture_and_fastmcp_server.ipynb`
- 완성본 대조(diff 전체 확인 4): `00`, `04`, `06`, `07` (학생본↔완성본 차이 전부 확인. `04`·`07` 학생본은 diff로 TODO 부분만 봄)
- 미확인: 웹 `02`, `03`, `05` 본문(05는 `wrap_model_call` 등장 횟수만 grep), 학생본 `02`, `03`, `05`

### Unit 08
- 웹(정독 6): `unit-08/index.html`, `01-mcp-client-and-tool-exposure-control.html`, `07-read-write-separation-and-hitl-interrupt.html`, `09-indirect-prompt-injection-and-pii-guardrails.html`, `mp10-vip-concierge-skill-and-semantic-memory.html`, `mp12-pii-guardrail-and-hitl-approval-desk.html`
- 웹(부분): `08-hitl-streamlit-approval-chatbot.html` 도입부(덤프 1~45행)와 실행 명령 안내 줄만
- 학생본(정독 2 + diff 3): `mp10_...`, `mp12_...` 전체 정독 / `01`, `07`, `09`는 완성본과의 diff 전체 + `07` 셀 [4]~[9] 원문
- 미확인: 웹·학생본 `02`~`06`(Skill·압축·Store·런타임 컨텍스트), `08` 본문 대부분

### Unit 09
- 웹(정독 5): `unit-09/index.html`, `01-gev-verification-and-typesafe-contracts.html`, `05-parallel-and-orchestrator-workflows.html`(셀 15 직전까지), `07-supervisor-and-hierarchical-agent-teams.html`, `mp11-mcp-multi-agent-research-team.html`
- 웹(부분): `01b-typesafe-jev-basics-and-langchain-decisions.html` 도입부(환경 안내)만
- 학생본(정독 1 + diff 3): `mp11_...` 전체 정독 / `01`, `05`, `07`은 완성본과의 diff 전체
- 미확인: 웹·학생본 `01c`, `02`, `03`, `04`, `06`

### 공통 미확인
- 노트북을 실행하지 않았음(읽기 전용). "미완성 상태에서 어느 셀이 죽는가"는 코드 읽기에 따른 추정임.
- 전반부(Unit 01~06)에서 `init_chat_model`, Streamlit, `async/await`가 실제로 어떻게 소개됐는지는 담당 범위 밖이라 미확인.
- Windows에서 stdio MCP 하위 프로세스가 주피터 이벤트 루프와 충돌하는지 여부는 미확인(안내 문구가 없다는 사실만 확인).

---

## 1. 추가 확인 사항 4건에 대한 직접 답

### (1) Unit 07-01이 전반부를 어떻게 이어받는가 / `00_python_bridge`를 학생이 알 수 있는가
- **단원 차원의 브리지는 index에 있고 질이 좋다.** `unit-07/index.html:26` "전반부(Unit 01~06)에서는 개발자가 미리 정해 둔 순서(질문 → 검색 → 평가 → 답변)대로 움직이는 RAG 파이프라인을 완성했습니다", `:174` "내부에서는 우리가 Unit 05에서 배운 LangGraph StateGraph 노드와 조건부 간선 위에 미들웨어 훅이 정확히 배치되어 돌아갑니다". "전반부까지의 성취와 한계 / 새 능력 / 다음 단원으로 넘기는 위기" 3칸 구성도 있음.
- **그러나 01절 본문 자체에는 복습 장치가 없다.** `01-function-calling-and-tool-loop.html:36`은 곧바로 "가장 흔한 오해가 …"로 시작하고, 전반부에서 쓰던 `client.responses.create`(Responses API)와 지금 쓰는 `init_chat_model`·`HumanMessage`의 관계를 한 줄도 설명하지 않는다. 선수 지식 표기는 웹이 아니라 학생본 [0]에만 있다: "사전 지식: `Unit 03-01` 채팅 메시지 구조(`HumanMessage`, `AIMessage`), `Unit 04` 기본 모델 호출". 웹만 읽는 학생은 이 한 줄도 못 본다.
- **`00_python_bridge`는 index에서 3번 안내된다**(`index.html:184`, 시간표 `:202` 부근, 실습 출발 콜아웃 `:272`). 따라서 "존재를 알 수 없다"는 아님. 다만 문제가 셋 있다.
  1. 안내 경로가 **완성본**이다: `:272` "자율 워밍업 노트북(`notebooks/unit-07/00_python_bridge.ipynb`)". 학생용(`notebooks-student/…`)은 언급이 없어, 안내대로 열면 TODO가 이미 채워진 정답본을 보게 된다.
  2. 01절 웹·학생본 어디에도 00으로 가는 링크가 없다. index를 건너뛰고 01부터 여는 학생은 모른다. 반대로 00 [0]은 "01강 재고 조회 함수를 읽을 때는 ③의 기본 데코레이터(셀 18, 20)와 ⑤의 허용 선택지(셀 36, 38)부터 확인하세요"라고 01을 가리키는데, 01의 도구는 `Literal`을 쓰지 않는다(`book_code: str`).
  3. index 소개는 "데코레이터와 `with` 문법"뿐인데 실제 00은 6종(컨텍스트 매니저·클로저·데코레이터·dataclass·Annotated/Literal·**async/await·gather**)이다. 06강(MCP)과 09-05강에서 반드시 필요한 ⑥ 비동기 절이 index 소개에서 빠져 있다.

### (2) 후반부 웹 절의 "평문 절반·output-note 2~4개"는 가벼움인가 부족인가
**절마다 갈린다. Unit 07·08의 기초 절은 "가벼워서 좋다", Unit 09와 MCP 절은 "설명이 모자라다".**
- 가벼워서 좋은 쪽: `07/01`(output-note 4개 모두 실제 출력값을 짚음. 예 `:310` "대괄호 블록은 모델의 원시 응답 기록이므로 아래 Tool Calls: 줄부터 읽으면 됩니다" — 초보자가 실제로 겁먹는 지점을 정확히 짚음), `07/04`(장난감 `get_weather` 하나로 훅 순서만 관찰), `08/07`(노트 3건 장부로 approve→reject→edit을 같은 틀로 3회 반복, output-note 6개), `08/09`(output-note가 한계를 정직하게 말함: `:129` "정규식 목록에 없는 표현은 남을 수 있으므로", `:449` "쿠폰이 발급되지 않은 핵심 안전장치는 … 최소 권한 분리입니다").
- 모자란 쪽:
  - `09/01`: 코드 블록 15개에 output-note **1개**(`:547`). 가장 설명이 필요한 출력이 방치됨 — 셀 5 "[시도 2] 통과=True"(`:197`), 셀 13 "최종 상태: 정산 확정 (총 2회 시도)"(`:512`)에서 **코드 검증은 통과했는데 LLM 평가자가 1차를 반려한 이유**를 본문이 풀어 주지 않는다. `RawDraftOutput`과 `SettlementDraft`를 왜 둘로 나눴는지는 `:348` 한 문장뿐.
  - `07/06`: output-note 2개. `ainvoke` 단독 호출 결과가 문자열이 아니라 `[{'type': 'text', 'text': …, 'id': 'lc_…'}]` 블록 리스트로 나오는데(`:195` 부근) 해설이 없다. 직전 5개 절에서 도구 결과는 줄곧 문자열이었으므로 학생은 "내가 틀렸나" 한다. 같은 모양이 MP-11에서 `json.loads(result.content[0].text)`로 다시 나온다.
  - `09/05`·`09/07`: output-note 개수는 8·6개지만 일부는 내용이 없다. `09/05:80` "실모델이 준비되었습니다", `09/07:101` "실제 gpt-6-luna 모델이 준비되었습니다", "그래프가 완성되었습니다". 반대로 `09/07:221`의 실제 출력 "회비 정보는 확인할 수 없어요"(일정 워커가 자기 범위 밖 질문에 답한 흔적 — Supervisor가 왜 필요한지 보여 주는 가장 좋은 재료)는 해설에서 다루지 않는다.
- 요약: 후반부는 **산문을 줄이고 코드 주석에 설명을 옮긴** 구조다. API 한두 개를 따라 치는 절에서는 이 방식이 읽기 편하지만, "왜 이렇게 설계했는가"가 본질인 절(GEV, Send/리듀서, 계층형)에서는 주석이 '무엇을 하는 줄인지'만 말하고 '왜'가 빠진다.

### (3) MCP(06·07절)의 새 환경 의존성
- **Node/npx/외부 서버/추가 API 키는 전혀 요구되지 않는다.** 두 절 모두 저장소 안 파이썬 FastMCP 서버 3개(`apps/unit-07/servers/weather_server.py`, `memo_server.py`, `apps/unit-07/mcp_care_server.py`)를 `Client(Path)` stdio로 띄운다. `07:322` "코드 실습은 별도 계정 없이 저장소의 로컬 … 조합으로 동일한 원칙을 재현합니다". 설치는 `uv sync --locked` 한 줄, 키는 `OPENAI_API_KEY`뿐이며 "2절까지는 키 없이, 3절부터 모델 호출"이라고 구분까지 해 준다. **환경 부담은 낮고 안내도 충분.**
- **문제는 예고와 실제의 불일치다.**
  - `unit-07/index.html:178` "공식·상용 MCP 서버 4종을 연결합니다", `:263` "외부 공식 MCP 서버들을 LangGraph 에이전트에 동시 연결" ↔ 실제 07절은 상용 4범주를 **표 한 개**로 소개만 하고(`07:322` 앞뒤), LangGraph 그래프도 안 쓴다(`07:36` "다단계 상태 그래프 조립은 Unit 09에서 다룹니다"). 파일명도 `commercial-mcp-servers-with-langgraph`.
  - `index.html:258` "stdio vs Streamable HTTP 전송 방식, FastMCP 서버 제작 및 도구 스키마 검증" ↔ 06절에 Streamable HTTP는 없고(grep 0건), 서버는 **제작하지 않고 22줄짜리를 읽기만** 한다(`06:36`).
  - index를 읽고 Context7·GitHub·Tavily를 직접 붙일 줄 알았던 학생은 기대가 꺾이고, 반대로 "Node를 깔아야 하나" 미리 걱정한 학생은 헛걱정을 한다.
- 실패 대처 안내는 얇다. 하위 프로세스가 안 뜰 때(가상환경 불일치, 경로 오류)의 증상·대처가 없고, 유일한 운영 경고는 "서버 안에서 `print()` 금지"(`06:81`)인데 이 절에서 학생은 서버를 고치지 않으므로 지금 당장 쓸모가 없다.

### (4) Unit 08·09의 PostgreSQL 등 환경 요구
- **PostgreSQL·Docker는 요구되지 않는다.** grep 결과 unit-08/09 웹·학생본 전체에서 `postgres`/`15432`/`docker` 0건. 체크포인터는 전부 `InMemorySaver`, 장기 기억은 `InMemoryStore`. `08/07:428`은 "`checkpointer=InMemorySaver()` 연결 누락" 실수만 경고하고, `08/08` 출력 해설은 "네 파일 모두 별도 DB 없이 InMemorySaver만으로 동작"이라고 명시.
- 새로 등장하는 환경 의존성은 둘이다.
  1. **Streamlit 실행(08-08)**: `uv run streamlit run …` 명령 4개와 `http://localhost:8501`(`08/08:408`)을 준다. 종료 방법·포트 충돌 대처는 없음. 또 `08/08:28`에 "예제 파일명의 `13b_` 접두어는 구 버전 단원 번호에서 유래했으며 통합 완성 앱은 `apps/unit-07/02_hitl_approval_chatbot.py`에 있습니다"라는 **편집 이력성 설명**이 학생 본문에 있어, Unit 08 실습인데 파일은 13b·unit-07 경로를 오가게 된다.
  2. **`TYPESAFE_API_KEY`(MP-12, 09-01b, 09-01c)**: `08/mp12:30`, `09/01b:30` "TYPESAFE_API_KEY와 OPENAI_API_KEY 두 키로 실제 TypeSafe Jev 분류 서버 … 호출". **발급처·발급 방법 안내가 없고**, `.env.example:18`은 "(선택 · 비워 두면 교육용 보정 모드로 즉시 실행)"이라 하는데 노트북 주석은 "대역(Mock) 없이 Jev 실서버 직접 연결"(mp12 학생본 [2])이라 **서로 반대 말을 한다.** 어느 쪽이 맞는지는 실행하지 않아 미확인. 모두 "부록 D · 선택 심화"라 정규 진도에는 영향이 없다는 점이 완충 장치.
- 조용히 바뀌는 설정: `use_responses_api=False`가 `08/09:72`에서 **설명 없이** 처음 붙고 09-02~07에도 계속 나온다. 이유 설명은 `09/07`의 주석 "문자열 content와 깔끔한 pretty_print 출력용" 하나뿐. 그 결과 같은 단원 안에서 `.text`(07-01, 09-05)와 `.content`(08-09, 09-01, 09-07)가 섞여 쓰인다.

---

## 2. 단원별 판정

### Unit 07 — 도구·미들웨어·MCP

**체감 난이도: 4.5 / 10** — 절마다 새 API 1~2개를 장난감 도구로 먼저 보여 주고 프레시마켓에 한 번 적용하는 틀이 일정하다. 06강에서 `async with`·`await`가 한꺼번에 들어오며 5.5로 잠깐 오른다.

**TODO 부담: 절당 4~5개, 거의 전부 1줄, 정답을 불러 주는 힌트.**
- 베껴 쓰기 사례: 01 학생본 [9] "TODO 3: `ToolMessage(content=str(obs), tool_call_id=tc["id"])`를 생성해 보세요", 06 학생본 [6] "힌트: `await tools[0].ainvoke({"city": "서울"})` 형태로 1줄을 작성합니다", 07 학생본 "힌트: `[t for t in all_tools if t.name in READ_ONLY_ALLOWLIST]` 한 줄로 작성합니다", 04 학생본 TODO 1 힌트는 `print(f"[before_model] …")` 문장 전체.
- 백지 훈련(TODO 5)도 도구 정의는 이미 채워져 있고 `model.bind_tools([...])` 한 줄만 남는다(01 학생본 [17]). 06·07은 백지 훈련이 마크다운 지시문뿐이고 코드 셀이 없다(06 학생본 [13]).
- 본문에 없는 것을 요구하는 TODO: 정독한 01·04·06·07에서는 **없음**.
- 미완성 가드: 불균일. 01 [9]는 `if tool_msg is not None:`로 보호하지만, TODO 4(`pass`)를 안 채우고 [12]를 실행하면 ToolMessage 없이 2번째 모델 호출이 나가 바로 앞 [10]에서 일부러 보여 준 400 오류가 그대로 난다(추정, 미실행). 06 TODO 3(`tools=[]`)은 죽지는 않지만 도구 없이 모델이 지어낸 날씨를 답해 **틀린 줄 모르고 지나간다**.

**`00_python_bridge` 학생본은 본편과 품질이 다르다(자동 생성 흔적).**
- [10] "TODO 3: `make_counter` 구현 — `make_counter` 핵심 로직 구현" / 예외 문구 "입력 검증 후 정의된 스키마대로 결과 반환" — 과제와 무관한 문장. 정답은 `nonlocal`을 쓰는 내부 함수 4줄인데 학생본에는 `nonlocal` 예시 코드가 한 줄도 남아 있지 않다(설명은 [8]의 문장뿐). 그런데 [14]는 "셀 4에서 `nonlocal count` 줄을 지우면 어떤 오류가 발생하는지"를 묻는다 — 그 줄은 학생이 직접 써야 하는 줄이다.
- [35] "TODO 4: `lookup_policy` 구현 — `lookup_policy` 핵심 로직 구현" — 실제 요구 형식은 [33] 마크다운 3번째 불릿에만 있다.
- [3] `raise NotImplementedError` 뒤에 "TODO 2" 주석이 놓여 있고, [5]·[7]은 가드가 없어 TODO 1을 안 채우면 연속으로 죽는다.
- [0] "(셀 18, 20)"은 설명 셀 포함 번호인데 각 셀 제목은 "셀 7", "셀 8"식 번호를 쓴다 — 번호 체계가 둘.
- [0] "함수 본문·SQL 쿼리·인자를 직접 채워" — SQL은 이 노트북에 없다.
- 즉 "기초가 약한 학생을 위한 워밍업"이 단원에서 **가장 힌트가 불친절한** 노트북이다.

**비계 수준: 높고 일정.** 정독한 4개 절 모두 primer 1 + pitfall 1~3 + 단계별 애니메이션 + 실제 출력. 뒤로 가도 줄지 않는다. 다만 06·07은 primer 자리가 비유가 아니라 "학습 목표 & 사전 지식" 목록으로 바뀌고 비유는 "🔑 한 줄 비유:" 한 문장으로 축소된다.

**막힐 만한 지점**
1. 06강 첫 실행 셀부터 `async with MCPAdapter(Client(WEATHER_SERVER)) as adapter:` + 최상위 `await`(`06` 코드 셀 3). 사전 지식은 "Unit 04-05 파이썬 async / await 비동기 기초"(`06:51`) 한 줄. 00 브리지 ⑥이 정확히 이걸 다루는데 06에서 가리키지 않는다.
2. 04강의 훅 시그니처 `(state, runtime)`, `(request, handler)`(`04:105`)에서 `runtime`·`request`가 무엇을 담는지 설명 없음. index는 "6단계 훅 실행 순서 추적"(`index:248`)을 예고하지만 04절이 직접 실습하는 훅은 3개다(`before_agent` grep 0건). 08-01 선수 지식은 "Unit 07 04~05강의 `@wrap_model_call`"인데 04절에는 표 1회 언급뿐.
3. 04강 "ToolRetryMiddleware와 ModelFallbackMiddleware는 … 선언 문법만 시연"(`04:234`). 정직한 서술이지만 학생은 재시도·폴백이 실제 동작하는 모습을 한 번도 못 본다.
4. index의 MCP 예고와 실제 내용 불일치(위 1-(3)).

**잘 된 점**
- 01강의 순서: 스키마 확인 → 인사 vs 재고 질문 대조 → 손으로 1회 왕복 → **일부러 400 오류 내 보기** → 루프. 실패를 먼저 보여 주고 규칙을 세운다.
- 장난감 도메인(도서 재고·날씨)으로 원리를 먼저 잡고 프레시마켓은 4절에서 "함수는 한 줄도 고치지 않고" 도구만 추가(`01` 4절). 도메인 규칙 무게가 거의 0.
- 06·07의 "2절까지는 키 없이 로컬, 3절부터 모델 호출" 구분.
- 07강의 `add_memo` 제외 Allowlist가 그대로 08-01의 출발점이 된다.

**단원 진입/이탈 연결**: 진입은 index가 책임지고 양호, 01절 본문은 단절. 이탈은 우수 — `07:378` "다음 Unit 08-01에서는 … `LLMToolSelectorMiddleware`를 결합해", 08 index `:26` "어제(Unit 07 06~07강) 우리는 …". 웹 01·04절에는 요약·다음 절 예고가 없고(학생본에만 "핵심 요약" 셀이 있음), 06·07은 웹에도 있다 — 절마다 다르다.

---

### Unit 08 — 컨텍스트·하네스

**체감 난이도: 5 / 10 (정독 범위 01·07·09 기준)** — 미들웨어 조립이 중심이고 장난감 예제가 유지된다. 02~06(Skill·압축·Store·런타임 컨텍스트)은 미확인이라 단원 전체 점수로 일반화하지 않는다.

**TODO 부담: 절당 4개. Unit 07보다 한 단계 커진다(1줄 → 3~12줄 조립), '힌트:' 표기는 사라지고 TODO 문장 자체가 정답을 서술.**
- 07 학생본 [4] TODO 1: `create_agent(...)` 전체(미들웨어+체크포인터 포함 약 12줄)를 `note_agent = None`에서 작성. 지시문에 `interrupt_on={…}`과 `checkpointer=InMemorySaver()`는 적혀 있으나 `model`, `tools`, `system_prompt`는 학생이 웹 본문을 보고 채워야 한다. **적절한 난이도 상승.**
- 07 TODO 2~4는 `Command(resume={"decisions": [...]})` 딕셔너리를 통째로 불러 준다. 감싸는 `note_agent.invoke(..., config=cfg_approve)`는 직접 써야 한다.
- 09 학생본 TODO 3: `PIIMiddleware` 2개 조립. `phone_kr` 정규식은 TODO 문장에 없고 위 마크다운/웹에서 가져와야 함. TODO 4 "(셀 c02·c04 참고)" — **내부 셀 ID가 노출**되어 학생은 어느 셀인지 알 수 없다.
- 01 학생본 TODO 2·3: `LLMToolSelectorMiddleware(model=model, max_tools=2)` 생성과 미들웨어 순서 배치 — 순서까지 문장으로 지정.
- 가드: 07은 [9]·[11]·[13]에 "아직 TODO n이 작성되지 않아…" 안내가 있으나, TODO 1을 안 채우면 그 사이 [6]·[7]이 `note_agent.invoke`에서 죽는다(`None`, 추정). 09의 TODO 2는 미완성 시 `return None`이라 **비밀번호가 든 입력이 차단되지 않고 실제 모델로 나간다** — 보안 수업의 미완성 기본값으로는 반대 방향.

**비계 수준: 정독 범위에서 단원 내 최고(07강).** 표 → 그림 3장 → 읽기 통과 → 삭제 정지 → A/B/C 세 셀. output-note가 "승인 전 남은 메모 키 ['temp','policy','draft']"처럼 실제 값을 짚는다. 01강은 output-note 3개 모두 유효. 09강은 pitfall 1개뿐이지만 해설이 정직하다.

**막힐 만한 지점**
1. **01강 제목·시수와 내용 불일치.** index `:177` "01강 MCP 예외 처리·동적 도구 노출 제어(6h)", `:222` "다중 MCP 서버 장애·타임아웃 복원력 확보와 wrap_model_call 기반 역할·단계별 도구 화이트리스트" ↔ 실제 01절에 예외 처리·타임아웃 내용 없음(grep 0건), 1절은 07-07의 Allowlist를 `memo_server`로 다시 하는 것. 6시간 배정에 평문 1.7만 자·코드 11블록.
2. 01강 코드 셀 6에서 미들웨어가 예고 없이 `async def`로 바뀐다(`01:272`). 이유는 절 맨 끝 pitfall(`:428` "비동기 MCP 에이전트에 동기 미들웨어만 등록하기")에서야 나온다. 07-04에서 동기 `def`로 배운 학생이 TODO 없이도 "왜 async?"에서 멈춘다.
3. 07강의 `paused["__interrupt__"][0].value["action_requests"][0]` 4단 접근(코드 셀 '삭제 질문')은 구조 설명 없이 주어진다. 출력 원문에 `review_configs`, `allowed_decisions`, `response_schema`가 한 줄로 쏟아지고 해설은 `respond` 하나만 짚는다.
4. 08강의 `13b_` 파일명과 `apps/unit-07/` 경로(위 1-(4)).
5. 09강 8시간 배정에 평문 1.7만 자·코드 9블록. 분량 대비 시수가 가장 헐겁다(시수 자체는 감사 대상이 아니나 학생 체감은 "하루 종일 이것만?").

**미니 프로젝트**
- **MP-10(필수 2h): 난이도 2.** `address = jun  # TODO 민지의 주소(minji)로 바꾸세요`(학생본 [4]), `store.get(minji, "favorite")`를 TODO 주석이 그대로 불러 줌([6]), 변수 하나 바꾸기([8]). API 키도 필요 없다(`mp10:30`). 배지는 "Unit 08 컨텍스트 종합"(`mp10:18`)이고 파일명은 `vip-concierge-skill-and-semantic-memory`인데 Skill·에이전트·런타임 컨텍스트는 한 줄도 안 쓴다. **도달은 누구나 가능하지만 '종합'이 아니다** — 05~06강에서 배운 것(에이전트+Store+user_id 주입)을 스스로 조립해 볼 기회가 단원에 없다.
- **MP-12(부록 선택): 난이도 2, 단 새 의존성.** `text.replace`, 변수 대입, `==` 비교. 그런데 준비 셀이 아직 안 배운 `TypeSafeClassifier`/`Choice`(09-01b 내용)를 쓰고 `TYPESAFE_API_KEY`를 요구한다. 파일명 `pii-guardrail-and-hitl-approval-desk`와 달리 `PIIMiddleware`·`HumanInTheLoopMiddleware`는 쓰지 않는다(학생본 [0] "미들웨어 대신 … 가볍게 체험").

**잘 된 점**
- 07강: "멈춰 있는 동안 원본 장부가 지워지지 않는다"를 매 단계 `NOTES.keys()` 출력으로 눈에 보이게 함. approve/reject/edit를 각각 새 `thread_id`로 분리해 상태 혼선을 없앰.
- 09강: 방어가 완전하지 않음을 출력으로 인정하고 최소 권한으로 귀결시키는 서사.
- 단원 index의 "초보자 단골 설계 실수 Top 3" 표(`index` 치트시트)는 04·06·07강을 증상으로 역참조.
- 환경: 전 절 인메모리. PostgreSQL 없음.

**단원 진입/이탈 연결**: 진입 우수(07-07 → 08 index → 08-01이 같은 `memo_server.py` 재사용). 이탈 양호 — `09` 핵심 요약의 "다음 강의(Unit 09 01강 · GEV 루프)" 예고. 다만 09강 끝에서 09-01로 넘어갈 때 **도구가 create_agent 미들웨어에서 StateGraph 직접 조립으로 바뀐다**는 예고는 없다.

---

### Unit 09 — 루프·멀티에이전트

**체감 난이도: 7 / 10** — 01강에서 두 단원 만에 `StateGraph`·`TypedDict`·조건부 간선으로 돌아가고, 05강 `Send`+리듀서, 07강 서브그래프+래퍼 노드+구조화 라우터까지 절마다 새 구조 개념이 2~3개씩 겹친다. 그런데 해설 밀도는 오히려 낮아진다.

**TODO 부담: 절당 4~5개. 1줄짜리와 4~8줄짜리가 섞임. 가드는 세 단원 중 가장 잘 되어 있다.**
- 베껴 쓰기: 07 학생본 TODO 3 "아래 `'if False:'`의 False를 `'steps > MAX_TOP_ROUTES'`로 바꿔" / 05 TODO 1 힌트는 `*(agent.ainvoke({...}) for _, agent, prompt in JOBS)` 제너레이터 전체 / 05 TODO 3 힌트는 `builder.add_conditional_edges("orchestrator", fanout_to_workers, ["run_worker"])` 전체 / 01 TODO 4 힌트 `builder.add_conditional_edges("evaluate_llm", should_retry, {...})`.
- 스스로 써야 하는 쪽: 01 TODO 2(`@model_validator` 안 조건+`raise ValueError`), 05 TODO 4·5(`asyncio.gather`로 두 워커 동시 호출 — 프롬프트 문자열까지 직접), 07 TODO 1·2·5(`create_supervisor(...).compile()` 6~8줄). 07 TODO 2는 "(아래 writer_team 참고)"라 바로 밑 완성 예시를 보고 쓰면 되고, `supervisor_name="research_lead"`는 TODO 문장에 없지만 그 예시에 있다.
- 본문에 없는 것을 요구하는 TODO: 정독 범위에서는 없음. 다만 **핵심 개념이 TODO에서 빠진다** — 05강의 `Send` 팬아웃 함수와 리듀서 선언, 07강의 래퍼 노드·`TopRoute` 스키마는 전부 제공 코드다. 학생이 치는 것은 간선 한 줄과 `if` 조건이라, 다 채워도 "오케스트레이터를 내가 만들었다"는 감각이 남지 않는다.
- 가드: `if reviewer is None: print("위 TODO 1을 먼저 완성하세요.")`(01), `.get("final_guide", "위 TODO 2~3을 먼저 완성하세요.")`(05), `if club_supervisor is None:`(07) — 일관되고 친절.

**비계 수준: 개수는 유지, 질이 떨어진다.**
- 01강: primer가 "학습 목표와 사전 지식" 목록, 비유는 절마다 🔑 한 줄. pitfall 3개는 유효. **output-note 1개**(위 1-(2)).
- 05강: output-note 8개 중 3개가 "준비되었습니다/완성되었습니다"류. 진짜 값을 짚는 것은 `:232` "순차 5.56초 → 병렬 2.07초(약 2.7배 단축)" 등.
- 07강: `:337` "2계층 컨텍스트 격리 구분 — output_mode="last_message" vs 상위 래퍼 노드" 콜아웃과 `:697` "멀티에이전트 5대 패턴 선택 기준" 표는 단원 전체에서 가장 가치 있는 정리.
- 01·05강 웹에는 "실습 전 · 설치 라이브러리" 블록이 없다(07강에는 있음).

**막힐 만한 지점**
1. **64일차 하루 분량.** index `:187` "06강 멀티에이전트 핸드오프·Swarm(4h) + 07강 Supervisor·2팀 계층형(2h) + MP-11 필수(2h)". stats 기준 06 = 22,948자·코드 16블록, **07 = 27,640자·코드 19블록(담당 범위 최대)인데 2시간**. 07 학생본은 25셀·375줄. 07강 2절 하나에 `create_supervisor` 2개 + `TeamState` + `TopRoute` + 구조화 라우터 + 래퍼 노드 2개 + 조건부 간선이 들어 있다.
2. **05강 `Send`와 리듀서.** `05:254` "리듀서가 없으면 … LangGraph 기본 LastValue 채널의 InvalidUpdateError가 발생하므로" — 내부 구현 용어가 설명 없이 나오고 실제 오류를 보여 주지는 않는다(07-01은 400 오류를 직접 냈던 것과 대비). `Send("run_worker", {...})`가 받는 dict가 그래프 상태가 아니라 "작업 패킷"이라는 점(`run_worker(task: dict)`)도 주석 한 줄이 전부. 이 절도 2시간.
3. **01강 진입 낙차.** 직전 08-09까지 5일간 `create_agent(middleware=[...])`만 쓰다가 `StateGraph`·`add_conditional_edges`·`TypedDict` 5필드 상태로 전환. 브리지는 `01:32` "사전 지식: Unit 04 구조화 스키마 바인딩, Unit 05 StateGraph와 조건부 간선" 한 줄. Unit 05는 일정상 한참 전이다. 또 index 제목은 "타입 안전 도구 계약"인데 본문은 도구가 아니라 정산 초안의 Pydantic 계약을 다룬다.
4. 01강의 `RawDraftOutput` vs `SettlementDraft`, `evaluate_llm`이 `{}`를 반환하는 이유 — 한 문단(`:348`)에 압축.
5. 07강 `create_supervisor` 인자명 `prompt=`/`system_prompt=` 혼동은 pitfall(`:168` "설치된 langgraph-supervisor 0.0.31 버전에서")과 TODO 문구 양쪽에서 경고 — 잘 막아 둠. 단 "0.0.31"이라는 버전 고정 표현은 학생에게 "이 API 곧 바뀌나?" 불안을 준다.
6. `use_responses_api=False`와 `.text`/`.content` 혼용(위 1-(4)).

**미니 프로젝트 — MP-11(필수 2h): 난이도 2.5.**
`await client.list_tools()` 한 줄, 문자열 2개 채우기, `info["schedule"]`(학생본 [4]·[6]·[8]). API 키 불필요(`mp11:30`). index는 "[섹션 2 종합]"(`index:242` 부근)이고 파일명은 `mcp_multi_agent_research_team`인데 **에이전트가 하나도 없다** — 내용은 07-06강의 MCP 호출 복습. 새로 나오는 `StdioTransport(command=sys.executable, …)`(`mp11:61`), `client.call_tool`, `json.loads(result.content[0].text)`는 모두 제공 코드. 도달은 쉽지만, 방금 6개 절에 걸쳐 배운 서브에이전트·병렬·Swarm·Supervisor를 **스스로 조립해 보는 과제가 단원에 없다.**

**잘 된 점**
- 01강: 그래프 전에 일반 `for` 루프로 생성–평가를 손으로 돌린다(셀 5). EVT-102(100,000원÷3명)로 "3회 모두 실패 → 검토 보류"를 실제 출력으로 보여 줌.
- 05강: 병렬 전에 전문가 1명 단독 호출(셀 4) → 순차 시간 측정 → gather, 그리고 맑음/비 두 조건 대조.
- 07강: 단일 Supervisor(장난감) → 하위 팀 **단독 실행 확인**(셀 8) → 상위 조립 → 도구만 교체해 프레시마켓 재사용.
- 미완성 가드와 `.get(..., "검토 보류")` 패턴.
- 환경: 인메모리만. PostgreSQL 없음.

**단원 진입/이탈 연결**: index 브리지 우수(`:26` "Unit 08을 마치며 … 안전벨트를 잘 매었다고 …"). 01절 본문 브리지는 약함. 이탈: 07절 끝 5대 패턴 표가 단원 정리 역할을 하고 Unit 10(Deep Agents)으로의 연결은 index 3칸 구성에 있다. 07절 "다음 강의 예고"는 Unit 10이 아니라 MP-11만 가리킨다.

---

## 3. 학생이 포기할 위험이 가장 큰 지점 (상위 5)

1. **Unit 09 64일차(06강 4h + 07강 2h + MP-11 2h).** 담당 범위에서 분량이 가장 큰 두 절(22.9천 자·16블록, 27.6천 자·19블록)이 같은 날이고, 가장 큰 07강이 2시간. 근거: `unit-09/index.html:187`, stats.tsv W행, 07 학생본 25셀·375줄. 계층형 그래프는 개념 5~6개가 한 절에 겹친다.
2. **Unit 09-01 진입.** 미들웨어 조립 세계에서 `StateGraph` 직접 조립으로 되돌아가는데 복습은 "사전 지식" 한 줄(`09/01:32`), 코드 15블록에 output-note 1개(`:547`). "코드 검증은 통과했는데 왜 LLM 평가가 반려했나"(`:197`, `:512`)가 해설되지 않는다.
3. **Unit 09-05의 `Send`·리듀서(2h).** `InvalidUpdateError`·`LastValue`가 용어만 던져지고(`09/05:254`) 실패 재현이 없다. `asyncio.gather` + `async def` 노드 + `Send`가 한 절에 동시 등장.
4. **Unit 07-06 첫 비동기 셀.** 후반부에서 처음으로 `async with`/`await`/`ainvoke`가 필수가 되는데 선수 안내는 `06:51` 한 줄, 00 브리지 ⑥으로의 연결 없음, 실패 시 대처 없음. 여기에 index의 "상용 MCP 4종·Streamable HTTP·서버 제작" 예고(`07/index.html:178, 258, 263`)와 실제가 달라 "내가 뭘 빠뜨렸나" 혼란이 겹친다.
5. **`00_python_bridge` 학생본.** 기초가 약한 학생을 위한 유일한 장치인데 TODO 3·4 문구가 무의미하고(셀 [10], [35]) 가드가 없어 [5]·[7]이 연달아 죽는다. index는 완성본 경로를 안내한다(`index.html:272`). 가장 도움이 필요한 학생이 가장 불친절한 노트북을 만난다.

(차순위) `TYPESAFE_API_KEY`: 발급 안내 없음 + `.env.example:18`과 노트북 주석의 모순. 선택 부록이라 순위에서 뺐다.

---

## 4. 세 단원을 관통하는 관찰

- **난이도 곡선이 TODO가 아니라 본문에 실려 있다.** 본문 개념 난이도는 07(4.5) → 08(5) → 09(7)로 오르는데, TODO는 세 단원 내내 "1줄, 정답 낭독" 또는 "제공된 예시 바로 아래에서 따라 쓰기"다. 가장 어려운 구조(Send, 래퍼 노드, 구조화 라우터)는 TODO 대상에서 빠진다. 학생본을 다 채워도 스스로 설계해 본 경험이 쌓이지 않는다.
- **미니 프로젝트 3개가 모두 '종합'이 아니다.** MP-10·MP-11·MP-12는 난이도 2~2.5의 3단계 변수 채우기이고, 파일명(구 기획의 흔적으로 보임)·배지("컨텍스트 종합", "섹션 2 종합")와 실제 내용이 어긋난다. 본문 5~7 → MP 2로 **난이도가 역전**된다. 초보자에게 성공 경험을 주는 장점은 있으나, 각 2시간 필수 시수에 비해 내용이 10~15분 분량이다.
- **index의 예고가 실제 절보다 크다.** 07 index(MCP 4종·Streamable HTTP·서버 제작·6단계 훅), 08 index(MCP 예외 처리·타임아웃), 09 index(타입 안전 도구 계약). 절 본문은 초보자에 맞게 줄였는데 index·제목이 따라오지 않았다.
- **비계의 '형식'은 유지되나 '내용'이 얇아지는 구간이 있다.** primer가 비유 대신 학습 목표 목록으로(07-06, 07-07, 09-01), output-note가 "준비되었습니다"로(09-05, 09-07) 채워진다.
- **환경 부담은 세 단원 모두 낮다.** `OPENAI_API_KEY` + `uv sync --locked`만으로 정규 절 전부 실행 가능. PostgreSQL·Docker·Node 없음. 이 점은 명확한 강점.

---

## 5. 개선 방향 (수정은 하지 않음)

1. **`00_python_bridge` 학생본 정비**: TODO 3·4에 본편 수준의 힌트(정답 구조 1~2줄), 미완성 가드, 셀 번호 체계 통일. index `:272`의 경로를 학생본으로. 06강 도입부와 09-05강 pitfall에서 "⑥ 비동기 절"로 역링크.
2. **07-01 웹 도입부에 전반부 연결 2~3문장**: Responses API로 직접 부르던 호출과 `init_chat_model`·메시지 객체의 대응, 학생본 [0]의 "사전 지식" 줄을 웹에도.
3. **index 예고를 실제 절에 맞추기**(07: MCP 4종은 "표로 소개, 실습은 로컬 3종", Streamable HTTP·서버 제작·6단계 훅 표현 조정 / 08-01: 예외 처리·타임아웃 문구 / 09-01: "타입 안전 도구 계약"). 배지 문자열은 건드리지 않고 설명 문장만.
4. **09-01·09-05·09-07에 '왜'를 짚는 output-note 보강**: 09-01 셀 5·13(코드 통과 후 LLM 반려), 07-06 단독 호출의 블록 리스트 모양, 09-07 `:221` 워커의 범위 밖 응답. "준비되었습니다"류 노트는 그 자리로 교체.
5. **09-05에서 리듀서 없는 실패를 한 번 보여 주기**(07-01의 400 오류 방식), `Send` 패킷과 그래프 상태의 차이를 문단으로.
6. **09-01 도입에 Unit 05 복습 브리지**(StateGraph 최소 예 또는 요약 콜아웃) — 미들웨어에서 그래프로 돌아오는 이유를 한 문단.
7. **64일차 부하 재검토**: 07강 3절(프레시마켓 재적용)·백지 훈련을 스터디 심화로 표시하는 등 2시간 안에 필수로 볼 범위를 본문에서 구분.
8. **미니 프로젝트**: 제목·배지·파일명과 내용 정렬. MP-10은 05~06강의 에이전트+Store, MP-11은 서브에이전트나 Supervisor 1개를 실제로 조립하는 "도전 확장" 단계를 한 칸 추가(현 3단계는 워밍업으로 유지).
9. **TODO 난이도 계단**: 단원 뒤로 갈수록 힌트를 "정답 줄"에서 "어느 절 어느 셀 참고"로 낮추고, 09에서는 `Send` 팬아웃이나 래퍼 노드 중 하나를 TODO로. 08-09 TODO 4의 "셀 c02·c04" 표기 정리, TODO 2 미완성 기본값을 차단 쪽으로.
10. **설정 일관성**: `use_responses_api=False`가 처음 붙는 08-09에 이유 한 줄, `.text`/`.content` 중 하나로 통일 또는 차이 설명. 08-01의 `async def` 미들웨어는 등장 시점에 이유를 먼저.
11. **환경 안내 보완**: `TYPESAFE_API_KEY` 발급 방법과 `.env.example:18` 문구 정합, 08-08의 `13b_` 유래 설명 삭제와 Streamlit 종료·포트 충돌 한 줄, MCP 하위 프로세스가 안 뜰 때의 점검 순서.
