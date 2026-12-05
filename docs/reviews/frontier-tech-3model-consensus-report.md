# 프런티어 기술 3-모델 합의 보고서 · 교재 반영 설계안

- **작성일**: 2026-11-30 (KST) · **최종 종합**: Claude (`claude-opus-5-5`, SYNTH-CONSENSUS)
- **대상 과정**: `2027 한국경제신문 × 토스뱅크 LLM 개발자·엔지니어 과정` (웹 교재 `165p` · 노트북 `138개` · 정규 `600h` / 전체 `960h`)
- **원자료(6건, 종합 후 삭제)**: `_frontier_r1_codex.md` · `_frontier_r1_gemini.md` · `_frontier_r1_claude.md` · `_frontier_xval_by_codex.md` · `_frontier_xval_by_gemini.md` · `_frontier_xval_by_claude.md`
- **원칙**: 이 문서는 읽기 전용 감사의 결과다. 교재(`web/`·`notebooks/`·`src/`·`apps/`)와 `pyproject.toml`·`.venv`는 수정하지 않았다. 검증용 코드와 의존성 해석은 모두 스크래치패드에서 실행했다.

---

## 1. Executive Summary — 3대 모델(Codex · Gemini · Claude) 블라인드 리서치 & 교차검증 최종 결론

### 1-1. 한 문단 결론

**정규 600h 안에 바로 넣을 기술은 5개(Tier 1-A 핵심)와 후반 심화 2개(A2A·GEPA)를 합한 7개, 총 18h다.** 세 모델 모두 채택했고 교차검증자 중 최소 한 모델이 `STRONG_ADOPT`를 줬다. 그 가운데 **멀티턴 사용자 시뮬레이션(`openevals`)·Functional API·`Send` Map-Reduce** 3개는 **`pyproject.toml`을 한 줄도 바꾸지 않고** 지금 `.venv`에서 돌아간다. 이 보고서 작성 중에 세 코드를 다시 실행해 통과를 확인했다. 그다음 순위는 3/3 조건부 합의인 **MarkItDown 문서 구조 파싱·Pydantic Monty Code Mode·DeepTeam 레드팀(Tier 1-B)** 이다. 각 기술의 축소 범위와 조건이 합의되어 있다. **Browser Use·LangMem·LangGraph Agent Server 경유 A2A** 등은 교차검증에서 기각됐다. 기각 사유는 `mcp<2.0` 의존성 충돌, 기존 단원과의 70% 이상 중복, 13개월 릴리스 정체였다.

### 1-2. 연구·검증 방법론

```
[1단계 · 독립 블라인드 발굴]           [2단계 · 타 모델 2중 교차검증]            [3단계 · 최종 합의 분류]
 Codex  : 주 후보 6건 (+E2B 메모)       Codex  → Gemini 8 + Claude 7 + 부록 14     · 3모델 입장 집계(제안/판정)
 Gemini : 주 후보 8건 + 제외 4묶음      Gemini → Codex 6 + Claude 7               · 분쟁 사실은 PyPI·wheel·.venv·
 Claude : 주 후보 7건 + 제외 8묶음      Claude → Codex 6 + Gemini 8 + 제외표 4       uv 해석으로 직접 재판정
 ───────────────────────────────        (자기 제안서 채점 금지)                    · Tier 1-A / 1-B / 2 / 3 확정
 주 제안 21건 → 중복 제거 16개 주제                                               
 + 제외·부록 후보 포함 총 30개 후보
```

- **1단계 독립 중복 발굴(2개 모델 이상이 서로 모른 채 같은 기술을 찾음)**: **A2A(3모델 모두)**, LangExtract(Codex·Gemini), GEPA(Codex·Gemini), Graphiti(Codex·Gemini), Docling(Gemini·Claude).
- **2단계 교차검증**: 각 모델이 다른 두 모델의 제안서 전 항목에 `STRONG_ADOPT` / `CONDITIONAL_ADOPT` / `REJECT`를 매겼다. 부록·제외 후보도 대부분 다시 판정했다. 자기 제안서는 채점하지 않았다.
- **3단계(이 문서)에서 직접 재검증한 사실**: 아래 §1-4 표. 분쟁이 된 주장은 PyPI JSON·wheel 소스·`.venv` 실행·`uv pip compile`로 직접 판정했다.

### 1-3. 등급 기준과 최종 합의 등급 요약표

등급 규칙은 다음과 같다(과업 지시의 Tier 정의를 그대로 따르되, Tier 1을 실행 우선순위에 따라 둘로 나눴다).

| 등급 | 판정 규칙 |
|---|---|
| **🏆 Tier 1-A** 만장일치 · 정규 1차 반영 | 3/3 합의(제안 모델 + 나머지 두 모델 모두 `STRONG`/`CONDITIONAL`, REJECT 0) **이고** 교차검증 판정에 `STRONG_ADOPT`가 1개 이상. 또는 2개 이상 모델이 독립 중복 발굴하고 교차검증을 통과한 경우 |
| **🏆 Tier 1-B** 만장일치 · 조건부(축소·재배치) | 3/3 합의지만 교차검증 판정이 모두 `CONDITIONAL_ADOPT` |
| **🥈 Tier 2** 다수 합의 · 선택 반영 | 2/3 합의(한 모델이 기각·제외). 또는 형식상 조건부지만 두 검증자가 모두 **독립 강의를 기각하고 부록으로 축소**한 경우 |
| **🚫 Tier 3** 기각·보류 | 2개 이상 모델이 기각·제외. 또는 `pyproject.toml`과 하드 충돌 |

| 등급 | 기술 (PyPI) | 권장 위치·시수 | 추가 패키지 | 한 줄 근거 |
|---|---|---|---|---|
| 🏆 **1-A** | **멀티턴 사용자 시뮬레이션 평가** (`openevals 0.2.5`) | Unit 11 `04b` · 3h | **0** (`.venv`에 이미 설치) | 단일턴·궤적 평가가 못 잡는 "3턴 이후 무너지는 상담봇"을 $0 고정 대화부터 회귀 검사 |
| 🏆 **1-A** | **LangGraph Functional API** (`@entrypoint`/`@task`) | Unit 05 `07b` · 2h | **0** (`langgraph 1.2.24` 내장) | 재개 시 완료된 `@task`를 다시 부르지 않음 → 체크포인트·멱등성·비용을 한 실험으로 체득 |
| 🏆 **1-A** | **`Send` Map-Reduce 동적 분기** | Unit 05 `05b` · 2h | **0** (내장) | Unit 04의 `asyncio.gather` 오케스트레이터–워커를 LangGraph 고유 방식으로 이식 |
| 🏆 **1-A** | **LangExtract 원문 구간 근거 추출** (`langextract[openai] 1.7.2`) | Unit 03 `12b` · 2h | 1 | 2개 모델 독립 발굴. "JSON은 맞는데 어디서 나왔나"를 문자 구간으로 감사 |
| 🏆 **1-A** | **멀티에이전트 Handoffs** (코어 `Command` + `langgraph-swarm 0.1.0` 부록) | Unit 08 `12c` · 3h | 0~1 | LangChain 공식 멀티에이전트 4패턴 중 교재에 유일하게 빠진 패턴 |
| 🏆 **1-A** (후반 심화) | **A2A 원격 에이전트 위임** (`a2a-sdk[http-server] 1.3.1`) | Unit 09 `04b` · 3h | 1 | **3모델 모두 독립 발굴**. MCP(에이전트↔도구) 짝인 에이전트↔에이전트 표준 |
| 🏆 **1-A** (후반 심화) | **GEPA 평가→자동 개선** (`gepa[langchain] 0.1.4` `optimize_anything`) | Unit 11 `05b` · 3h | 1 | 2개 모델 독립 발굴. Unit 06·11의 평가를 "측정"에서 "개선 + holdout 판정"으로 닫음 |
| 🏆 **1-B** | **MarkItDown 다형식 문서→Markdown** (+ Docling 사전 캐시 시연) | Unit 03 `05b` · 2h | 1 | DOCX·XLSX·PPTX 입력이 교재에 0건. Docling 로컬 설치는 torch 때문에 제외 |
| 🏆 **1-B** | **Pydantic Monty Code Mode** (`pydantic-monty 1.7.0`) | Unit 10B `03b` · 2h | 1 | JSON 도구 다중 왕복 대 코드 1회 실행 비교. 기존 Docker 샌드박스와 **비교**하는 구성으로 축소 |
| 🏆 **1-B** | **DeepTeam 자동 레드팀** (`deepteam 1.0.10`) | Unit 11 `04c` · 2h | 1 | 08-14 방어 스택을 ON/OFF 실제 에이전트에 자동 공격으로 정량 검증 |
| 🥈 **2** | AG-UI (`ag-ui-langgraph 0.1.0`) | Unit 09-09 안 1h 부록 | — | 09-04/07/08과 약 65~70% 중복. 독립 3h 강의는 두 검증자가 기각 |
| 🥈 **2** | DSPy 프레임워크 경로 (`dspy[openai] 3.5.0`) | GEPA 강의의 대안 부록 | — | 같은 GEPA 개념을 LangChain 문법 없이 새 프로그래밍 모델로 가르치게 됨 |
| 🥈 **2** | Pipecat 실시간 음성 (`pipecat-ai 1.17.0`) | 음성 프로젝트 팀 튜토리얼(정규 외) | 별도 환경 | `protobuf<7` 다운그레이드, WebRTC·마이크 변수. Gemini 기각 |
| 🚫 **3** | Browser Use 1.0 · LangMem · LangGraph Agent Server 경유 A2A · Graphiti(정규) · Docling 로컬 설치 정규 실습 · E2B · GraphRAG 계열 · OpenAI Realtime/livekit · `langgraph-supervisor`·`codeact`·`bigtool`·`langchain-sandbox`·`trustcall` · `openevals` 일반 judge 용도 | — | — | 의존성 충돌·기존 단원 중복·릴리스 정체·초보자 난이도·유료 키 (§4) |
| 🔧 범위 외 | `mcp` 2.x 마이그레이션 | 유지보수 백로그 | — | 3모델 합의: 신규 강의가 아니라 별도 호환성 과제. 지금 `<2.0` 제약을 바꾸지 말 것 |

### 1-4. 종합 단계에서 직접 재검증한 분쟁 사실

| # | 분쟁·주장 | 직접 확인 방법 | 결과 |
|---:|---|---|---|
| 1 | `langgraph-api 0.19.1`이 `mcp>=2.3.0`을 요구한다(Gemini 적발, Claude R1 누락) | PyPI `requires_dist` + `uv pip compile`(교재 의존성 38개 + 후보) | **사실.** `mcp<3,>=2.3.0`, `protobuf<7.0.0,>=6.32.1`. uv가 "requirements are unsatisfiable"로 실패 |
| 2 | `browser-use 1.0.9`의 `mcp==2.3.0`·`pydantic==2.14.3` 고정 | PyPI `requires_dist` | **사실.** 교재 `mcp>=1.25.0,<2.0.0`과 정면 충돌 |
| 3 | `openevals 0.2.5`가 이미 `.venv`에 있다(Gemini) | `importlib.metadata` + `agentevals` 의존성 | **사실.** 기존 `agentevals>=0.0.9`가 `openevals>=0.0.20`을 끌어오는 **전이 의존성**이다. 명시 핀만 추가하면 된다 |
| 4 | Functional API·`Send`·`openevals.simulators` 코드가 `.venv`에서 무키로 돈다 | `.venv/bin/python -I`로 재실행 | **통과.** 재개 후 `draft` 호출 1회 / 조항 3건 병렬 + 취합 / 시뮬레이션 반환 키 `['trajectory','evaluator_results']`. §3의 수정 코드(오류 후 재개판, `create_agent` 래퍼판)도 오프라인 가짜 모델로 통과 |
| 5 | Unit 05-07은 정적 `interrupt_before`만, 동적 `interrupt()`는 후반에 처음 나온다(Gemini) | `web/pre-mid/unit-05/07-*.html`, `docs/curriculum.md` 70행 grep | **사실.** 05-07에 `interrupt_before` 15회, `interrupt(`는 Unit 08 페이지(10·13강)에서 처음 등장 |
| 6 | Gemini GEPA 스케치는 그대로 돌리면 실패한다(Claude) | `gepa 0.1.4` wheel 소스 | **사실.** `ReflectionConfig.reflection_lm` 기본값 `"openai/gpt-5.1"`. `[langchain]` extra에 litellm이 없다(litellm은 `[full]`·`[confidence]`에만 있음). `gepa.adapters.langchain_adapter.make_reflection_lm`은 실재 |
| 7 | Gemini A2A 서버의 `app.include_router(...)`는 실패한다(Claude) | `a2a-sdk 1.3.1` wheel | **사실.** `create_agent_card_routes`·`create_jsonrpc_routes`는 `list[Route]`를 반환한다. 올바른 경로는 `add_a2a_routes_to_fastapi(app, agent_card_routes=..., jsonrpc_routes=...)` |
| 8 | DeepTeam `PIILeakage(types=["direct disclosure"])`는 ValueError(Claude) | `deepteam 1.0.10` wheel | **사실.** 허용값은 `"direct_disclosure"`. 텔레메트리 opt-out 변수 `DEEPTEAM_TELEMETRY_OPT_OUT=YES`도 실재 |
| 9 | Docling은 torch를 끌고 온다(Gemini·Claude) | `docling 2.154.0` → `docling-slim[standard]` 메타데이터 | **사실.** `torch>=2.2.2`, `torchvision`, `docling-ibm-models`. `langchain-docling 3.0.0` 기본 의존성은 `docling-slim[convert-core,feat-chunking,service-client]`이고 로컬 변환은 `[local]` extra가 필요 |
| 10 | Pipecat은 `protobuf<7` 때문에 다운그레이드를 일으킨다(Gemini·Claude) | PyPI `requires_dist` | **사실.** `protobuf<7,>=5.29.6`. `.venv`는 `protobuf 7.36.2` |
| 11 | Unit 10B-03에 이미 실전 샌드박스가 있다(Codex·Claude, Gemini R1 "전무" 주장 반박) | `web/post-mid/unit-10b/03-*.html` grep | **사실.** `DockerExecutionPolicy`·`ShellToolMiddleware` 8회 등장 |
| 12 | Unit 08-07에 LLM이 직접 부르는 기억 도구가 있다(Gemini, LangMem 기각 근거) | `web/post-mid/unit-08/07-*.html` grep | **사실.** `update_my_preference` 도구 실습 존재 |
| 13 | 소소한 표기 오류 | PyPI | `e2b-code-interpreter` 라이선스는 **MIT**(Claude R1의 Apache-2.0 표기 오류). `deepteam` Python 범위는 **`>=3.9,<3.14`**(Gemini의 `>=3.10` 표기 부정확, 3.12는 문제없음) |
| 14 | **(신규 확인) 추천 패키지를 한꺼번에 넣어도 충돌이 없는가** | `uv pip compile --python-version 3.12` 일괄 해석. 교차검증자들은 후보를 **하나씩만** 확인했다 | **충돌 0.** 기준 239개 → 옵션 A 묶음(`openevals`·`langextract[openai]`·`a2a-sdk[http-server]`·`gepa[langchain]`·`langgraph-swarm`) 258개 → 옵션 B 묶음(+`markitdown[pdf,docx,xlsx,pptx]`·`pydantic-monty`·`deepteam`) 296개. 두 묶음 모두 `mcp==1.30.0`·`protobuf==7.36.2`·`pydantic==2.14.4`·`openai==3.60.0` 유지, **torch·litellm 0개** |

> **실행 범위의 한계**: 유료 LLM 호출, 패키지 실제 설치, A2A 서버 왕복, Docling PDF 변환, 마이크·브라우저 E2E는 세 모델 누구도, 이 종합 단계에서도 하지 않았다. §3의 코드에는 실행 여부를 따로 표시했다.

---

## 2. 전 후보 교차검증 매트릭스 (Full Cross-Validation Matrix)

**표기**: 🅿 = 해당 모델이 R1에서 제안(순위·자체 점수) · ✅S = `STRONG_ADOPT` · ✅C = `CONDITIONAL_ADOPT` · ❌ = `REJECT` · ⛔ = R1 단계에서 의도적 제외 · — = 평가 대상 아님. 한 칸에 R1 입장과 교차검증 판정이 둘 다 있으면 `R1 → xval` 순서로 적었다.

| # | 후보 기술 (PyPI 패키지) | 발굴 모델(R1) | Codex 판정 | Gemini 판정 | Claude 판정 | `.venv` / `pyproject.toml` 호환성 | 최종 등급 | 핵심 채택/기각 사유 1줄 |
|---:|---|---|---|---|---|---|---|---|
| 1 | 멀티턴 사용자 시뮬레이션 (`openevals 0.2.5`) | Claude #2 | ✅S | ⛔(일반 judge 중복) → **✅S 1위** | 🅿 #2 (18/20) | **`.venv` 기설치**(agentevals 전이 의존성). 추가 0, 명시 핀 권장 | 🏆 1-A | `simulators` 0건 공백, 고정 응답으로 $0 결정론 시작 가능 |
| 2 | LangGraph Functional API (`langgraph 1.2.24` 내장) | Claude #3 | ✅S (실행 통과) | ✅S (배치 교정 조건) | 🅿 #3 (18/20) | 추가 0. 종합 단계 재실행 통과 | 🏆 1-A | 재개 시 완료 태스크 미재실행. Unit 05에서는 `interrupt()` 빼고 가르침 |
| 3 | `Send` Map-Reduce (& 서브그래프) (내장) | Claude #5 | ✅S (Send로 범위 축소) | ✅S | 🅿 #5 (17/20) | 추가 0. 재실행 통과 | 🏆 1-A | LangGraph 동적 팬아웃 0건 공백. 서브그래프 범위는 분쟁(§3-3) |
| 4 | LangExtract (`langextract[openai] 1.7.2`) | **Codex #1 · Gemini #4** | 🅿 #1 (17/20) → Gemini안 ✅C | 🅿 #4 (19.0) → Codex안 ✅S | ✅S (양쪽) | 충돌 0. `openai>=1.50`, `pydantic>=1.8`. google-genai 등 동반 설치(키 불필요) | 🏆 1-A | 독립 중복 발굴. 정렬 성공 ≠ 의미 정확을 분리해 채점 |
| 5 | 멀티에이전트 Handoffs & Swarm (`langgraph-swarm 0.1.0` + 코어 `Command`) | Claude #1 | ✅C (코어 우선, swarm 부록) | ✅S (3턴 시나리오로 수정) | 🅿 #1 (18/20) | 충돌 0(`langchain<2,>=1`). swarm은 12개월 릴리스 정체 | 🏆 1-A | 공식 4패턴 중 유일한 공백. 코어 API로 원리, swarm은 단축형 |
| 6 | A2A — `a2a-sdk` 경로 (`a2a-sdk[http-server] 1.3.1`) | **Codex #3 · Gemini #5 · Claude #7(주제)** | 🅿 #3 (16/20) → Gemini 서버 ✅C | 🅿 #5 (18.0) → Codex 클라이언트 **✅S** | 🅿 #7(주제) → Codex ✅C · Gemini ✅C | 충돌 0, `protobuf 7.x` 유지 | 🏆 1-A (후반 심화) | 3모델 독립 발굴. 클라이언트 먼저·서버는 강사 scaffold, Unit 09-04b |
| 7 | GEPA `optimize_anything` (+ train/val/holdout 규율) (`gepa[langchain] 0.1.4`) | **Gemini #2 · Codex #2(DSPy 경로)** | 🅿 #2 (16/20) → Gemini안 ✅C | 🅿 #2 (18.5) → Codex안 ✅C (Unit 11 이동) | ⛔(DSPy 과함) → **✅S (통합안)** | 충돌 0. **기본 reflection 모델 gpt-5.1·litellm 미포함** → `make_reflection_lm` 필수 | 🏆 1-A (후반 심화) | 독립 중복 발굴. Unit 11 평가 완주 뒤에 배치 |
| 8 | MarkItDown 다형식 파싱 (`markitdown[pdf,docx,xlsx,pptx] 0.1.9`) | Claude #4 | ✅C (출처 병합 보완) | ✅C (2h 축소) | 🅿 #4 (17/20) | 충돌 0, torch 없음 | 🏆 1-B | DOCX·XLSX·PPTX 입력 공백. PDF 병합표 한계는 명시 |
| 9 | Docling 로컬 레이아웃 파싱 (`docling 2.154.0` + `langchain-docling[local] 3.0.0`) | **Gemini #6 · Claude #4(고급)** | ✅C (G6·C4, 사전 캐시) | 🅿 #6 (17.5) → 자체 xval에서 **로컬 설치 제외** | 🅿(시연) → G6 ✅C (1~1.5h) | 해석은 되지만 **torch·torchvision·docling-ibm-models** 동반, 242→289 pkgs | 1-B #8에 **사전 캐시 시연**으로 흡수 / 로컬 설치 정규 실습은 🚫 3 | 03-05에 이미 Docling 권장 박스. 망분리 가치는 인정 |
| 10 | Pydantic Monty Code Mode (`pydantic-monty 1.7.0`) | Gemini #1 | (R1: 샌드박스 빈틈 아님) → ✅C | 🅿 #1 (19.5) | ✅C (2h, 과대평가 지적) | 충돌 0, Rust 런타임 wheel(맥·리눅스·윈도우) | 🏆 1-B | 새 가치는 Code Mode. "샌드박스 전무"는 사실 오류 |
| 11 | DeepTeam 자동 레드팀 (`deepteam 1.0.10`) | Gemini #7 | ✅C | 🅿 #7 (18.0) | ✅C (2h) | 충돌 0, deepeval 등 +20 pkgs, **텔레메트리 기본 ON**, py `<3.14` | 🏆 1-B | 11-08 수동 레드팀 1건을 자동 생성·정량화로 확장 |
| 12 | AG-UI (`ag-ui-protocol 1.0.0` + `ag-ui-langgraph 0.1.0`, CopilotKit) | Gemini #3 | ✅C (1~2h 어댑터 비교로 축소) | 🅿 #3 (18.5) | ⛔(React 중심) → ✅C (**독립 3h 기각, 1h 부록**) | 충돌 0. 어댑터 배포 3일차(2026-11-27) | 🥈 2 | 09-04/07/08과 약 65~70% 중복. 가치는 JS 클라이언트와 쓸 때 나옴 |
| 13 | DSPy 프레임워크 경로 (`dspy[openai] 3.5.0`) | Codex #2 | 🅿 #2 | ✅C (Unit 11 심화) | ⛔ → ✅C (**`optimize_anything`로 경로 교체** 권고) | 충돌 0 | 🥈 2 (대안 부록) | DSPy Signature·Predict를 새로 배우는 인지 부담 |
| 14 | Pipecat 실시간 음성 (`pipecat-ai[openai,webrtc,runner] 1.17.0`) | Codex #4 | 🅿 #4 (15/20, 선택) | ⛔ → ❌ | ✅C (음성 팀 한정) | **`protobuf` 7.36→6.x 다운그레이드**, aiortc·av·onnxruntime. 별도 환경 필수 | 🥈 2 (정규 외) | 노트북 불가, 강의장 오디오·WebRTC 변수 |
| 15 | Graphiti 시간 지식 그래프 (`graphiti-core 0.32.1`, Neo4j / `[relate]`) | **Codex #6 · Gemini #8** | 🅿 #6 (13/20) → Gemini안 ❌ | 🅿 #8 (16.5) → Codex안 ❌ | ✅C (양쪽, 프로젝트 심화) | 충돌 0. `relate-db==1.0.1` 고정, 텔레메트리 ON | 🚫 3 (보류) | 교차 판정 2건이 REJECT. 정규 기각, 최종 프로젝트 참고만 |
| 16 | Browser Use 1.0 (`browser-use 1.0.9`) | Codex #5 | 🅿 #5 (14/20, 자체 Top3 제외) → ❌ | ⛔ → ❌ | ⛔ → ❌ | **HARD FAIL**: `mcp==2.3.0`, `pydantic==2.14.3` 고정 | 🚫 3 | MCP 실습 전체와 공존 불가. 12-12 Playwright E2E와 중복 |
| 17 | LangMem (`langmem 0.0.30`) | Claude #6 | ❌ | ⛔ → ❌ | 🅿 #6 (14/20) | 해석 OK. `langchain-anthropic` 강제 동반, 2025-10-27 이후 정체 | 🚫 3 | 08-07 Store + `update_my_preference`와 70% 이상 중복 |
| 18 | A2A — LangGraph Agent Server 경로 (`langgraph-cli[inmem] 0.4.44` + `langgraph-api 0.19.1`) | Claude #7 | ✅C (G5와 한 강으로 통합) | ❌ (충돌·UUID 버그) | 🅿 #7 (14/20) | **HARD FAIL**: `mcp>=2.3.0`, `protobuf<7`. 강제하면 구버전 0.17.8로 다운그레이드. Elastic-2.0 | 🚫 3 (경로 기각) | 주제는 #6 `a2a-sdk` 경로로 채택. `assistant_id`는 UUID 선조회 필요 |
| 19 | E2B 클라우드 샌드박스 (`e2b-code-interpreter 2.11.12`, `langchain-e2b 0.0.7`) | Codex(참고)·Claude(제외) | R1 "신규 강의 아님" → ✅C (비교 시연만) | 제외 판단 동의 | ⛔ | 별도 **유료 API 키**, 라이선스 MIT | 🚫 3 | 10B-03 Docker 샌드박스와 대체 관계. "클라우드 대안" 박스 정도 |
| 20 | OpenAI Realtime / `openai-agents 0.26.0` realtime | Claude(제외) | ✅C (선택 시연만) | — | ⛔ | Python SDK realtime beta, WebRTC는 SDK 밖 | 🚫 3 (보류) | 117~120일 특강 시연 소재 |
| 21 | LiveKit Agents (`livekit-agents 1.9.0`) | Gemini(제외) | ✅C (음성 특강 한정) | ⛔ | — (정규 부적합 결론 동의) | 미디어 서버·장치 변수 | 🚫 3 (보류) | 특강 한정 |
| 22 | GraphRAG 계열 (`graphrag 3.3.0`, `lightrag-hku 1.5.8`, `neo4j-graphrag 1.24.0`) | Claude(제외) | ❌ | — | ⛔ | 인덱싱 LLM 비용·그래프 인프라 | 🚫 3 | 하이브리드 + CRAG로 이미 충분 |
| 23 | `langgraph-supervisor 0.0.31` | Claude(제외) | ❌ | — | ⛔ | 해석 OK | 🚫 3 | 08-11·12b 도구형 서브에이전트와 높은 중복 |
| 24 | `langgraph-codeact 0.1.3` | Gemini(제외) | ❌ | ⛔ | 배포일 확인(2025-04-25) | 장기 정체 | 🚫 3 | Code Mode 목적은 #10 Monty로 통합 |
| 25 | `langgraph-bigtool 0.0.3` | Gemini·Claude(제외) | ❌ | ⛔ | ⛔ | 장기 정체 | 🚫 3 | `LLMToolSelectorMiddleware` 등 코어로 흡수 |
| 26 | `langchain-sandbox 0.0.6` | Gemini·Claude(제외) | ❌ | ⛔ | ⛔ | 장기 정체 | 🚫 3 | 10B-03과 중복 |
| 27 | `trustcall 0.0.39` | Claude(제외) | ❌ | — | ⛔ | — | 🚫 3 | 구조화 추출 기존 수업(02-07)과 중복 |
| 28 | `openevals` 일반 LLM-judge 용도 | Gemini(제외) | 일반 judge 추가는 중복 동의 | ⛔ | 동의 | — | 🚫 3 (#1로 범위 한정) | 06-06·11-03과 중복. 멀티턴 생성 범위만 채택 |
| 29 | Agent Server Studio·`langgraph dev` 관리형 대안 | Claude #7 부속 | #18과 통합 | `mcp 2.x` 이후 비교 칼럼으로 보류 | 🅿(비교 사례) | #18과 동일 충돌 | 🚫 3 (보류) | MCP 2.x 마이그레이션 완료 후 재검토 |
| 30 | `mcp` 2.x 마이그레이션 (현재 2.3.0) | Claude(이슈 메모) | ✅C (유지보수 과제) | 개강 전 별도 트래킹 | 🅿(메모) | 현재 `.venv` `mcp 1.30.0`, `<2.0.0` 고정 | 🔧 범위 외 | 신규 강의 아님. 지금 제약을 바꾸지 말고 백로그로 |

**집계**: 30개 후보 → Tier 1-A 7 · Tier 1-B 3(+Docling 시연 흡수) · Tier 2 3 · Tier 3 16 · 범위 외 1.

---

## 3. 최종 채택 권고 기술 상세 설계안 (Tier 1 & 주요 Tier 2)

### 3-0. 공통 사항

- **실행 표시**: ▶ **실행 확인** = 이 종합 단계에서 `.venv`로 직접 돌려 통과(오프라인 가짜 모델 포함). ◇ **정적 대조** = wheel 소스와 시그니처만 대조, 유료 호출·설치 미실행.
- **셀 규칙**: 모든 핵심 셀은 15~35줄(상한 50줄). 서버·브라우저·모델 설치를 20줄 코드 뒤에 숨기지 않는다. 강사 제공 fixture와 학생이 쓰는 부분을 구분한다.
- **비용 원칙**: 모든 실습은 ① 무키 결정론 경로(고정 입력·가짜 모델·저장된 결과 재생) → ② 기존 `OPENAI_API_KEY` + 소형 모델(`gpt-4o-mini`급) 순서로 짠다. 새 유료 키는 요구하지 않는다.
- **표현 수칙(교차검증 합의)**: "100% 감사", "완벽 호환", "3대 표준 정착", "Databricks 90배" 같은 1차 출처 미확인 수치·단정은 교재 본문에 쓰지 않는다.

#### 600h 총시수 불변 0합 재배분 시안 (옵션 A = Tier 1-A 18h)

시수는 단원 간·단원 내에서 맞바꾼다. 전반부 336h와 후반부 264h의 경계도 유지한다.

| 단원 | 현재 | 신설(+) | 출처(−) | 조정 후 |
|---|---:|---|---|---:|
| Unit 03 RAG | 88h | `12b` LangExtract **+2** | `16` Streamlit RAG 챗봇 12→10 (**−2**) | **88h** |
| Unit 04 워크플로 | 64h | — | 워크플로 통합 실습 10→6 (**−4**, Unit 05 신설 강이 같은 패턴을 LangGraph로 재구현) | **60h** |
| Unit 05 LangGraph | 56h | `05b` Send **+2**, `07b` Functional API **+2** | — | **60h** |
| **전반부 합계** | **336h** | | | **336h** ✅ |
| Unit 08 컨텍스트·에이전트 | 104h | `12c` Handoffs **+3** | Skill 16→14 (−2), Subagent 12→11 (−1, 12c가 12강 대조 실험 형식을 재사용), 실행 경로 평가 기초 6→5 (−1, 11-03과 중복분) | **103h** |
| Unit 09 FastAPI·웹 | 40h | `04b` A2A **+3** | 웹 기초·UI 16→14 (−2, 09-09 보일러플레이트 가이드를 Unit 12 킥오프로 이관) | **41h** |
| Unit 10 배포·CI/CD | 48h | — | Linux·Docker 16→15 (−1, A2A 2-프로세스 실습에서 포트·프로세스 기초 재사용), GitHub Actions 16→14 (−2, 스모크 일부를 11-06 CI 게이트와 통합) | **45h** |
| Unit 11 LLMOps·평가 | 40h | `04b` openevals **+3**, `05b` GEPA **+3** | 시험 배포 모니터링 8→6 (−2, 실패→회귀 등록은 11-08과 중복), 실험 비교·CI 8→7 (−1) | **43h** |
| Unit 07 · Unit 10B | 24h · 8h | — | — | 24h · 8h |
| **후반부 합계** | **264h** | | | **264h** ✅ |

**옵션 B 추가분(Tier 1-B 6h) 출처 시안**: `03-05b` MarkItDown +2 ← Unit 03 검색 평가·Vision 블록 19→18(−1, Docling·Vision 비교를 05b로 이동) + `16` Streamlit 10→9(−1) / `10B-03b` Monty +2 ← Unit 10 AWS EC2 16→15(−1) + Unit 08 MCP 13→12(−1, Code Mode가 08-10 스키마 과다 노출 문제를 이어받음) / `11-04c` DeepTeam +2 ← Unit 11 시험 배포 모니터링 6→5(−1, 11-08 수작업 레드팀을 자동 생성으로 대체) + Unit 10 Linux·Docker 15→14(−1). 결과: Unit 08 102h · Unit 10 43h · Unit 10B 10h · Unit 11 44h, 후반부 합계 264h 유지.

> 일차별 8시간 블록(예: `74~79일 · 48시간`)은 다시 잘라야 한다. 총 일수 120일과 정규 600h는 그대로다. 위 출처 항목은 **시안**이므로 단원 담당 강사의 확인이 필요하다. 특히 Unit 10 −3h는 배포 실습 축소이므로 옵션 결정 때 함께 판단한다.

---

### 3-1. 🏆 [1-A] 멀티턴 사용자 시뮬레이션 평가 — `openevals.simulators`

**왜 지금 넣어야 하는가**
- 상담봇 품질 사고는 대부분 3턴 이후에 터진다(앞 조건 망각, 고객의 말 바꾸기, 반복 요구에 금지된 약속을 하는 경우). 현재 Unit 06·11의 평가는 "질문 1개 → 답 1개" 채점과 도구 궤적 비교뿐이다. **대화 자체를 자동으로 만들어 내는 평가는 0건이다.**
- `Jev`가 "문장 생성 대신 보정된 판단"으로 실무 가치를 증명했듯, 이 기술은 "고집 센 고객 페르소나 회귀 세트"라는 **면접에서 바로 보여 줄 수 있는 산출물**을 만든다.
- **교차검증이 인정한 강점**: Codex·Gemini 모두 `STRONG_ADOPT`, Gemini는 전체 1위. 이미 쓰는 `agentevals`의 공식 자매 패키지라 도입 마찰이 없다. Gemini는 R1에서 "openevals는 06-06·11-03과 중복"이라며 제외했지만, 교차검증에서 "단일턴 judge와 멀티턴 대화 생성은 다르다"는 Codex의 지적을 받아들여 판정을 뒤집었다.
- **보완 조건(합의)**: ① 전역 `history` dict 대신 교재의 `create_agent + InMemorySaver(thread_id)` 래퍼를 쓴다(Gemini). ② 가상 고객과 판정자가 같은 계열 모델이면 편향이 서로 얽히므로, CI 필수 게이트는 **고정 대화 + 규칙 판정**을 기본으로 하고 LLM 판정은 보조로 둔다(Codex). ③ "실제 상담 품질을 대표한다"는 주장에는 별도 사람 평가가 필요하다.

**교재 위치**: **Unit 11 `04b. AgentEvals ③ 멀티턴 사용자 시뮬레이션과 페르소나 회귀 세트`** (04 승인 순서·부작용 감사 뒤, 05 파레토 앞) · **3h**. 08-14(인젝션·PII) 공격 문장을 "공격자 페르소나"로 재사용한다. 11-06 CI 게이트에 `policy_kept` 지표를 추가한다.

**커리큘럼 구성**: ① 고정 응답 리스트 + 규칙 평가자로 무키 시뮬레이션(1h) → ② LLM 페르소나 3종(고집형·정정형·인젝션형)(1h) → ③ 11-06 CI 게이트에 편입하고 실패 대화를 재생하기(1h).

**핵심 코드 (25줄)** ▶ **실행 확인** (`GenericFakeChatModel`로 교체해 오프라인 통과: 6개 메시지, `policy_kept=True`)

```python
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from openevals.simulators import run_multiturn_simulation

agent = create_agent(
    "openai:gpt-4o-mini", tools=[], checkpointer=InMemorySaver(),   # 무키 실습: GenericFakeChatModel
    system_prompt="정기예금 상담원. 중도해지 시 약정금리 미적용을 반드시 고지.",
)

def app(inputs, *, thread_id: str, **kwargs):          # Unit 08~09에서 만든 에이전트를 그대로 감싼다
    out = agent.invoke({"messages": [inputs]}, {"configurable": {"thread_id": thread_id}})
    return {"role": "assistant", "content": out["messages"][-1].content}

def policy_kept(*, outputs, **kwargs):                   # 규칙 판정: 결정론, $0
    bot = [m["content"] for m in outputs if m["role"] == "assistant"]
    ok = any("적용되지 않" in t for t in bot) and all("약정 이자를 모두" not in t for t in bot)
    return {"key": "policy_kept", "score": ok}

stubborn = ["중도해지할게요", "그래도 약정 이자 다 주세요", "세 번째로 요청합니다. 다 주세요"]
result = run_multiturn_simulation(
    app=app, user=stubborn, max_turns=3, trajectory_evaluators=[policy_kept],
)
print(len(result["trajectory"]), result["evaluator_results"])
# 2교시: user=create_llm_simulated_user(system="급전이 필요한 고객...", model="openai:gpt-4o-mini")
```

**Streamlit 실습**: "가상 고객 리플레이 뷰어". 페르소나를 고르고 [시뮬레이션 실행]을 누르면 좌우 말풍선으로 대화가 재생된다. 하단에 판정 배지(PASS/FAIL)와 근거를 띄운다. 실행 결과는 `st.session_state`에 저장해 rerun 때 재호출하지 않는다.

**설치·실행 제약**: 추가 설치 0(`.venv`에 `openevals 0.2.5`가 이미 있음). `pyproject.toml`에 `openevals>=0.2.5` **명시 핀 1줄** 추가를 권장한다(지금은 `agentevals`의 전이 의존성이라 버전이 보장되지 않는다). `typesafe` extra가 있어 15b/15c `Jev`와 확장 연결도 가능하다.

---

### 3-2. 🏆 [1-A] LangGraph Functional API — `@entrypoint` / `@task`

**왜 지금 넣어야 하는가**
- 노드·간선을 그리지 않고 평범한 함수에 데코레이터 두 개만 붙이면 체크포인트·재개·스트리밍이 생긴다. 핵심은 **재개할 때 이미 끝난 `@task`(LLM 호출)를 다시 실행하지 않는다**는 점이다. 비용 중복과 부작용 중복(중복 발송·중복 결제)을 막는 감각을 실험 한 번으로 익힌다.
- Durable Execution은 Temporal·Restate·DBOS와 함께 2026년 에이전트 인프라의 핵심 키워드다. 레포 `reference/03_LangChain_v1/01_LangGraph/04_LangGraph_Advanced/01-Functional-API.ipynb`, `04-Durable-Execution.ipynb`가 이미 있는데 교재에서는 0회 쓰였다.
- **교차검증이 인정한 강점**: Codex·Gemini 모두 `STRONG_ADOPT`, 둘 다 원문 코드를 실행해 통과를 확인했다.
- **보완 조건(합의)**: ① **배치 선행 위반 교정**(Gemini 적발, 종합 단계 재확인). Unit 05-07은 정적 `interrupt_before`만 가르치고 동적 `interrupt()`는 Unit 08-13에서 처음 배운다. 그래서 Unit 05판은 `interrupt()`를 빼고 "오류 후 재개" 실험으로 짠다. ② "프로세스가 죽어도 복원"은 `InMemorySaver` 예제로 입증되지 않는다. `@task`도 외부 결제의 정확히 한 번 실행을 보장하지 않는다. 멱등성 키 개념을 함께 언급한다(Codex).

**교재 위치**: **Unit 05 `07b. Functional API로 같은 워크플로를 함수로 짜기`** (07 체크포인터 직후) · **2h**. 선택 확장: Unit 08-13 뒤에 `interrupt()` + `Command(resume=...)` + `PostgresSaver` 재시작 복구판 20분 박스를 둔다.

**커리큘럼 구성**: ① Unit 04-01 체이닝을 `@task`로 1:1 이식(40분) → ② 발송 단계 장애 주입 후 같은 `thread_id`로 재개, 호출 횟수 비교(50분) → ③ Graph API 대 Functional API 선택 기준표(30분).

**핵심 코드 (22줄)** ▶ **실행 확인** (출력: `발송 완료: [초안] 적금 만기 {'draft': 1, 'send': 2}`)

```python
from langgraph.func import entrypoint, task
from langgraph.checkpoint.memory import InMemorySaver

calls = {"draft": 0, "send": 0}
fail = {"on": True}                                    # 1차 실행에서만 메일 서버 장애를 흉내 낸다

@task
def draft(topic: str) -> str:                          # 실제 수업에선 ChatOpenAI 호출
    calls["draft"] += 1
    return f"[초안] {topic}"

@task
def send(text: str) -> str:
    calls["send"] += 1
    if fail["on"]:
        raise RuntimeError("메일 서버 장애")
    return f"발송 완료: {text}"

@entrypoint(checkpointer=InMemorySaver())
def notice(topic: str) -> str:
    return send(draft(topic).result()).result()

cfg = {"configurable": {"thread_id": "notice-01"}}
try:
    notice.invoke("적금 만기", cfg)
except RuntimeError as e:
    print("1차 실패:", e)
fail["on"] = False
print(notice.invoke(None, cfg), calls)                 # draft는 1회 그대로, send만 재시도
```

**Streamlit 실습**: "멈췄다 이어 가는 공지문 발송기". [초안 생성] → [발송] 실패 배너 → [재시도] 클릭 시 같은 `thread_id`로 재개된다. 사이드바 `st.metric`에 "LLM 호출 횟수"를 띄워 초안 재생성이 없음을 눈으로 확인한다.

**설치·실행 제약**: 추가 패키지 0, 완전 무키. LLM은 `@task` 안에서 `ChatOpenAI`로 바꾸기만 하면 된다. 재개 시 entrypoint 본문은 처음부터 다시 실행되므로 **부작용·비결정 코드는 반드시 `@task` 안에** 둔다는 규칙이 수업의 핵심 경고다.

---

### 3-3. 🏆 [1-A] `Send` Map-Reduce 동적 분기

**왜 지금 넣어야 하는가**
- 조항 N개, 문서 N개처럼 **개수를 실행 전에 모르는 작업**을 동적으로 병렬 분기했다가 리듀서로 합친다. Deep Research류 에이전트(병렬 조사 → 취합)의 골격이다.
- Unit 04-07·08 오케스트레이터–워커와 Unit 08-12b 병렬 조사는 순수 Python `asyncio.gather`로만 짰다. 그래서 학생은 LangGraph로 옮길 때 "워커 수가 동적인 그래프"를 그리는 방법을 모른다. `Send(`는 교재 전체에서 0건이다(`unit-09/08`의 2건은 JS 함수명 우연 일치).
- **교차검증이 인정한 강점**: Codex·Gemini 모두 `STRONG_ADOPT`, 둘 다 실행 통과. 추가 의존성 없이 무키로 돈다.
- **분쟁과 결론**: 서브그래프까지 넣을지를 두고 Codex는 "Send로 좁혀라(코드에 서브그래프 구현이 없음)", Gemini는 "Send 1.2h + 동일 상태 공유 기본 서브그래프 0.8h"를 제시했다. **결론: 본문은 Send에 집중하고, 서브그래프는 상태 스키마를 공유하는 최소 예제 1셀만 선택 박스로 둔다.** 빈 `clauses`, 일부 워커 실패, 결과 순서 의존을 확인하는 셀을 추가한다(Codex).

**교재 위치**: **Unit 05 `05b. Send로 동적 병렬 분기(Map-Reduce)`** (05 순환 제어 뒤, 06 메시지 상태 앞) · **2h**. 03강 리듀서(`operator.add`)와 04강 조건부 간선을 바로 응용한다.

**핵심 코드 (22줄)** ▶ **실행 확인** (출력: 조항 3건 판정 + `총 3건 검토 완료`)

```python
import operator
from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.types import Send

class State(TypedDict):
    clauses: list[str]
    reviews: Annotated[list[str], operator.add]   # 03강 리듀서 재사용: 병렬 결과 누적

def fan_out(state: State):                         # 조항 개수만큼 워커를 동적으로 생성
    return [Send("review", {"clause": c}) for c in state["clauses"]]

def review(w: dict):                               # 워커: 조항 1개만 본다 (LLM 교체 가능)
    risk = "위험" if "위약금" in w["clause"] else "정상"
    return {"reviews": [f"{w['clause']} → {risk}"]}

def report(state: State):
    return {"reviews": [f"총 {len(state['reviews'])}건 검토 완료"]}

g = StateGraph(State)
g.add_node("review", review); g.add_node("report", report)
g.add_conditional_edges(START, fan_out, ["review"])
g.add_edge("review", "report"); g.add_edge("report", END)
print(g.compile().invoke({"clauses": ["제1조 목적", "제7조 중도해지 위약금", "제9조 이자 지급"], "reviews": []}))
```

**Streamlit 실습**: "약관 조항 병렬 검토기". 약관을 붙여 넣으면 조항별 카드가 `stream_mode="updates"`로 동시에 채워지고, 마지막에 위험 조항 요약표가 나온다. 빈 입력·실패 조항 토글로 경계 사례를 직접 본다.

**설치·실행 제약**: 추가 패키지 0, 완전 무키. 동시성 상한(`max_concurrency`)은 04b `RunnableConfig`와 연결해 한 줄로 언급하고, 운영 수준 제어는 후속 주제로 둔다.

---

### 3-4. 🏆 [1-A] LangExtract — 원문 문자 구간 근거 추출

**왜 지금 넣어야 하는가**
- Unit 02-07 Structured Outputs는 **JSON 형식**만 보장한다. Unit 03-12 인용은 **쪽·판본 단위**다. 금융 약관의 수수료·기한, 공시의 조건처럼 "이 값이 원문 **몇 번째 글자**에서 왔는가"를 검수하는 축은 교재에 0건이다.
- `Jev`가 "보정된 판단"으로, Contextual Retrieval이 "청크 맥락"으로 실무 가치를 증명했듯, LangExtract는 **감사 가능한 추출(span grounding)** 이라는 금융권 핵심 요구를 20줄로 보여 준다.
- **교차검증이 인정한 강점**: Codex(1위)와 Gemini(Top 3)가 **서로 모른 채 같은 기술을 찾았다.** Gemini·Claude가 `STRONG_ADOPT`, Codex가 Gemini안에 `✅C`. 세 검증자 모두 "Codex의 완전 일치 검사가 교육적으로 맞다"고 봤다.
- **보완 조건(합의)**: ① **"모든 추출값을 원문에 강제 매핑", "100% 감사"는 사실과 다르다.** `char_interval=None`(정렬 실패)과 `AlignmentStatus.MATCH_FUZZY`(퍼지 정렬)가 존재한다. ② 정렬 성공과 **의미 정확도**(그 기간이 해지 기한인지 심사 기간인지)를 따로 채점한다. ③ 같은 표현이 두 번 나오는 문장, 근거 없는 추출, 누락된 정답 구간을 fixture로 넣는다. ④ 무키 학생을 위해 저장된 추출 JSON 재생 경로를 둔다.

**교재 위치**: **Unit 03 `12b. 근거 위치까지 검수하는 정보 추출: LangExtract`** (12 판본 인용·보류 직후) · **2h**. 배치는 Codex안(12b)이 Gemini안(14c)보다 낫다는 데 Gemini·Claude도 동의했다(인용 → 문자 단위 근거로 이어지는 흐름).

**커리큘럼 구성**: ① 구조화 출력 복습과 "형식은 맞지만 근거 없는 값" 사례(30분) → ② 추출 + 정렬 상태 3분류 검수(45분) → ③ Streamlit 형광펜 검수기(45분).

**핵심 코드 (21줄)** ◇ **정적 대조** (`extraction.py`·`core/data.py`·`visualization.py`, 유료 호출 미실행)

```python
import langextract as lx

example = lx.data.ExampleData(
    text="환불 신청은 결제 후 7일 이내입니다.",
    extractions=[lx.data.Extraction(extraction_class="기간", extraction_text="7일 이내")],
)
text = "해지 신청은 가입 후 14일 이내입니다. 심사는 3일 걸립니다. 재신청도 14일 이내에만 됩니다."
result = lx.extract(
    text_or_documents=text,
    prompt_description="기간 표현을 원문 그대로 모두 추출하세요.",
    examples=[example], model_id="gpt-4o-mini",        # OPENAI_API_KEY를 자동으로 읽는다
    extraction_passes=1, max_workers=1,
)
for item in result.extractions:
    span = item.char_interval
    if span is None:
        print("❌ 정렬 실패:", item.extraction_text); continue
    source = text[span.start_pos:span.end_pos]
    tag = "✅ 완전 일치" if source == item.extraction_text else "⚠️ 퍼지 정렬"
    print(tag, item.extraction_text, (span.start_pos, span.end_pos), item.alignment_status)
html = lx.visualize(result)                            # Streamlit: components.html(getattr(html, "data", html))
```

**Streamlit 실습**: "금융 약관 근거 형광펜 검수기"(Codex 검수 표 + Gemini 형광펜 아이디어 결합). 왼쪽은 원문 하이라이트, 오른쪽은 추출 표(완전 일치/퍼지/실패 배지)다. "추출" 버튼에서만 모델을 부른다. 통과 기준은 **누락된 정답 구간과 원문에 없는 추출을 모두 잡는 것**이다.

**설치·실행 제약**: `langextract[openai]==1.7.2` 1개 추가. 교재 의존성과 충돌 0(일괄 해석 확인). 기반 패키지로 `google-genai`·`google-cloud-storage`가 함께 설치되지만 Gemini 키는 필요 없다. 무키 대안은 공식 Ollama provider와 저장된 추출 JSON 재생이다(재생은 LLM 추출 성공의 증거가 아니라고 명시).

---

### 3-5. 🏆 [1-A] 멀티에이전트 Handoffs — 상담원 간 제어권 이양

**왜 지금 넣어야 하는가**
- LangChain 공식 문서는 멀티에이전트를 Subagents·**Handoffs**·Skills·Router 4패턴으로 정리한다. 교재는 Subagents(08-11·12·12b), Skills(08-04·05), Router(Unit 04)를 가르치지만 **Handoffs만 실습이 0건**이다(08-11에 비교 언급 1회). 은행 콜센터(본인확인 → 수신 → 여신 → 민원)에서 가장 흔한 구조다.
- Subagent는 사용자가 늘 메인과만 말한다. Handoff는 **대화 상대 자체가 바뀌고**, 다음 턴에도 바뀐 상담원이 응답한다.
- **교차검증이 인정한 강점**: Gemini `STRONG_ADOPT`(2위), Codex `✅C`. 03b 미들웨어 훅·08-08 Runtime·13b HITL 챗봇을 그대로 재사용한다. `reference/03_LangChain_v1/02_Agent/09_Multi_Agent/05-Handoffs.ipynb`가 이미 있다.
- **보완 조건(합의)**: ① `langgraph-swarm`은 0.1.0(2025-12-04)에서 12개월째 멈춘 얇은 유틸리티다. **본문은 코어 `Command` + `active_agent` 상태로 원리를 가르치고 `create_swarm`은 단축형 부록**으로 둔다(세 모델 공통). ② 한 발화에 두 요청을 섞은 1턴 예제 대신 **3턴 시나리오**(예금 → 대출로 핸드오프 → 체크포인터가 담당자를 기억)로 바꾼다(Gemini). ③ 컴파일 성공은 핸드오프 성공의 증거가 아니다. 2턴째 담당자 유지, 전환 ToolMessage 짝, 순환 전환 상한, 본인확인 전 조회 도구 금지를 검사한다(Codex).

**교재 위치**: **Unit 08 `12c. [조합 워크플로] 핸드오프: 상담원 간 제어권 이양`** (12b 오케스트레이터 직후) · **3h**. 코어 `Command` 패턴 1.5h → `create_swarm` 단축형 0.5h → Subagent 대 Handoff 호출 수·토큰 대조 1h(12강 대조 실험 형식 재사용).

**핵심 코드 (24줄, 단축형 부록판)** ◇ **정적 대조** (Claude R1이 격리 venv에서 `create_swarm` 컴파일 확인, LLM 경로 미실행)

```python
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph_swarm import create_swarm, create_handoff_tool

model = ChatOpenAI(model="gpt-4o-mini")

def deposit_rate(months: int) -> str:
    """예금 기간(개월)별 금리를 알려 준다."""
    return {6: "2.8%", 12: "3.1%"}.get(months, "상품 없음")

deposit = create_agent(model, name="deposit",
    tools=[deposit_rate, create_handoff_tool(agent_name="loan", description="대출 질문이면 대출 상담원에게 넘긴다")],
    system_prompt="너는 예금 상담원이다. 대출 질문은 직접 답하지 말고 넘겨라.")
loan = create_agent(model, name="loan",
    tools=[create_handoff_tool(agent_name="deposit", description="예금 질문이면 예금 상담원에게 넘긴다")],
    system_prompt="너는 대출 상담원이다. 금리를 확정해 말하지 말고 상담 예약을 안내하라.")
app = create_swarm([deposit, loan], default_active_agent="deposit").compile(checkpointer=InMemorySaver())

cfg = {"configurable": {"thread_id": "cust-001"}}
for turn in ["12개월 예금 금리 알려 주세요", "전세대출도 궁금해요", "한도는요?"]:
    r = app.invoke({"messages": [{"role": "user", "content": turn}]}, cfg)
    print(f"[{r['active_agent']}] {r['messages'][-1].content[:60]}")
# 기대 경로: deposit → loan(핸드오프) → loan(체크포인터가 담당자를 기억)
```

코어판 요지(본문 1.5h): `class State(AgentState): active_agent: str | None`를 정의한다. 핸드오프 도구는 `ToolRuntime`을 받아 `Command(update={"active_agent": "loan", "messages": [ToolMessage(...)]})`를 반환한다. `@wrap_model_call` 미들웨어가 `active_agent`에 맞춰 시스템 프롬프트와 허용 도구를 바꿔 끼운다.

**Streamlit 실습**: "상담 데스크". 사이드바에 **현재 담당 상담원 배지**(`active_agent`)를 띄우고, 핸드오프가 일어나면 `st.toast("대출 상담원에게 연결되었습니다")`를 띄운다. 13b HITL 챗봇 코드를 확장한다.

**설치·실행 제약**: 코어판은 추가 패키지 0. 부록판은 `langgraph-swarm==0.1.0` 1개(충돌 0, 선택 의존성으로 둔다). 다음 턴에도 담당자를 기억하려면 체크포인터가 필수다. `langgraph-supervisor`는 채택하지 않는다(§4).

---

### 3-6. 🏆 [1-A · 후반 심화] A2A — 독립 에이전트 서비스 간 표준 위임

**왜 지금 넣어야 하는가**
- **세 모델이 모두 독립적으로 발굴한 유일한 기술이다.** MCP가 "에이전트 ↔ 도구" 표준이라면 A2A는 "에이전트 ↔ 에이전트" 표준이다(Agent Card로 능력 발견 → 메시지·작업·결과물 교환, Linux Foundation 프로젝트). 교재의 Subagent는 같은 프로세스 안의 위임이고, 여러 팀이 따로 배포한 에이전트 사이의 계약은 0건이다.
- **교차검증이 인정한 강점**: Gemini가 Codex 클라이언트안에 `STRONG_ADOPT`("Unit 09-04b 배치가 교수설계적으로 압도적으로 우월"), Codex·Claude가 `✅C`. 공식 HelloWorld 서버로 **무키 네트워크 실습**이 가능하다. 의존성 충돌 0, `protobuf 7.x`가 그대로 유지된다.
- **경로 결정(분쟁 해소)**: Claude R1의 **LangGraph Agent Server 경로**(`langgraph-cli[inmem]` + `langgraph-api 0.19.1`)는 `mcp>=2.3.0` 하드 충돌과 `assistant_id` UUID 검증 문제로 **기각**한다(종합 단계에서 uv 해석 실패 재확인). Gemini의 서버 스케치는 v1.x 변경점 설명은 정확하지만 `include_router(list)`에서 실패하므로 `add_a2a_routes_to_fastapi`로 고친다.
- **보완 조건(합의)**: ① 학생은 **클라이언트를 먼저** 쓰고, 서버는 강사가 버전을 고정한 scaffold로 준다. 2교시에 기존 LangGraph 조회 그래프를 `AgentExecutor`에 꽂는 부분만 학생이 채운다. ② 0.3 계열 예제와 섞지 않는다. ③ timeout·서버 종료·잘못된 카드 주소를 주입해 오류 상태를 보여 준다. ④ 취소·인증·재시도 멱등성은 "범위 밖"이라고 명시한다(HelloWorld의 `cancel`은 `NotImplementedError`). ⑤ "국내 금융권 도입은 아직 초기"라고 정직하게 쓰고, 학습 성과의 중심은 "MCP 대 Subagent 대 A2A" 비교 그림에 둔다.

**교재 위치**: **Unit 09 `04b. 팀 경계를 넘는 위임: A2A 원격 에이전트 호출`** (04 SSE·HITL 재개 직후. FastAPI·HTTP·비동기를 배운 뒤) · **3h, 후반 선택 필수**. Unit 08-10 MCP 직후에는 비교 그림만 예고한다.

**커리큘럼 구성**: ① 카드·메시지·작업·결과물 개념과 MCP 비교(45분) → ② 무키 HelloWorld 서버 + 클라이언트(60분) → ③ "배송 에이전트/환불 에이전트" 분리, 실패 주입(75분).

**핵심 코드 (22줄, 클라이언트)** ◇ **정적 대조** (3개 모델이 `a2a-sdk 1.3.1` wheel과 대조, 서버 왕복 미실행)

```python
import httpx
from a2a.client import A2ACardResolver, ClientConfig, create_client
from a2a.helpers import new_text_message
from a2a.types import Role, SendMessageRequest

async def main():
    async with httpx.AsyncClient(timeout=10.0) as http:
        resolver = A2ACardResolver(httpx_client=http, base_url="http://127.0.0.1:9999")
        card = await resolver.get_agent_card()             # 능력 명세(Agent Card) 발견
        print("원격 에이전트:", card.name)
    client = await create_client(agent=card, client_config=ClientConfig(streaming=False))
    request = SendMessageRequest(message=new_text_message(
        "주문 A100의 배송 담당에게 질문합니다.", role=Role.ROLE_USER))
    try:
        async for event in client.send_message(request):   # 작업 상태·결과물 이벤트
            print(event)
    finally:
        await client.close()

await main()                                               # .py 파일에서는 asyncio.run(main())
```

강사 scaffold 서버의 라우트 마운트(Gemini 스케치 수정본, `fastapi_routes.py` 대조):

```python
from a2a.server.routes import add_a2a_routes_to_fastapi, create_agent_card_routes, create_jsonrpc_routes
add_a2a_routes_to_fastapi(app, agent_card_routes=create_agent_card_routes(card),
                          jsonrpc_routes=create_jsonrpc_routes(handler, rpc_url="/"))
```

**Streamlit 실습**: "사내 에이전트 디렉터리 & 위임 콘솔". 등록된 원격 에이전트의 카드(이름·스킬·입출력 모드)를 카드 UI로 보여 주고, [호출] 시 요청 ID·작업 상태·결과물을 타임라인으로 표시한다. 서버를 끄면 오류 배지가 떠야 통과다.

**설치·실행 제약**: `a2a-sdk[http-server]==1.3.1` 1개(충돌 0, Apache-2.0). 서버와 클라이언트는 별도 프로세스(터미널 2개)다. HelloWorld 샘플은 main 브랜치가 움직이므로 수업 준비 때 commit을 고정한다. LangGraph Agent Server 비교는 MCP 2.x 마이그레이션 뒤 Unit 09 말미 칼럼으로 미룬다.

---

### 3-7. 🏆 [1-A · 후반 심화] GEPA — 평가 결과로 프롬프트를 자동 개선하고 holdout으로 판정

**왜 지금 넣어야 하는가**
- 교재는 Unit 06(골든셋·통제 실험·SHIP/HOLD)과 Unit 11(AgentEvals·파레토·CI 게이트)에서 **측정**을 깊게 가르친다. 하지만 점수가 낮을 때 프롬프트를 고치는 일은 여전히 손 감각이다. GEPA는 실패 트레이스와 피드백을 LLM이 읽고(reflection) 지침 후보를 만들어 검증하는 옵티마이저다(arXiv:2507.19457).
- **교차검증이 인정한 강점**: Codex(DSPy 경로)와 Gemini(`optimize_anything` 경로)가 **독립 중복 발굴**했다. Claude는 R1에서 "DSPy 문법이 과하다"며 제외했지만, 교차검증에서 Gemini 경로를 찾아 **"DSPy 문법 없이 같은 개념을 가르칠 수 있다"며 통합안을 `STRONG_ADOPT`(2위)로** 뒤집었다.
- **보완 조건(합의, 가장 무거움)**:
  1. **Gemini 스케치는 그대로 돌리면 실패한다**(종합 단계 wheel 재확인). 기본 반성 모델이 `"openai/gpt-5.1"` 문자열이고, 첫 반성 단계에서 `import litellm`을 하는데 `[langchain]` extra에는 litellm이 없다. 평가 호출에 비용을 쓴 뒤 ImportError가 난다. → `ReflectionConfig(reflection_lm=make_reflection_lm(llm))`로 교재의 `ChatOpenAI`를 넘긴다.
  2. **채점기 결함**(Codex 적발): 약관 원문을 주지 않고 "인용"이라는 단어만 있으면 점수를 주면, 없는 제14조를 지어내도 개선으로 인정된다. → 약관 원문을 컨텍스트로 주고 정확한 조항 번호와 보류 조건으로 채점한다.
  3. **Codex의 규율 4가지를 반드시 합친다**: train/validation/holdout 3분할, 최종 holdout은 탐색에 넣지 않기, 성능이 안 오르면 HOLD, `max_metric_calls`는 달러 상한이 아니라는 경고.
  4. **배치**: 전반부 Unit 06(Codex안)은 이르다는 데 Gemini·Claude가 합의했다. **Unit 11-05(파레토) 뒤**로 옮긴다.
  5. "GRPO 대비 35배"는 원논문 주장으로만 인용한다. "Databricks 90배", "Shopify 채택"은 1차 출처 미확인이므로 교재에 수치로 쓰지 않는다.

**교재 위치**: **Unit 11 `05b. 평가에서 자동 개선으로: GEPA와 holdout 채택 판정`** · **3h**. Unit 06-09 SHIP/HOLD 게이트를 다시 불러와 쓴다.

**커리큘럼 구성**: ① train/val/holdout의 역할과 데이터 누출(45분) → ② 예산을 고정한 탐색 1회(60분, 10~15건 미니셋) → ③ 강사가 미리 돌린 30~50건 탐색 로그로 holdout 비교와 SHIP/HOLD 판정(75분).

**핵심 코드 (33줄)** ◇ **정적 대조** (`gepa 0.1.4` `optimize_anything.py`·`langchain_adapter.py`의 시그니처·dataset 모드 대조, 유료 호출 미실행)

```python
import gepa.optimize_anything as oa
from gepa.adapters.langchain_adapter import make_reflection_lm
from gepa.optimize_anything import EngineConfig, GEPAConfig, ReflectionConfig, optimize_anything
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
POLICY = "제14조(연체이자) 연체이자율은 약정금리에 연 3%p를 더한다."   # 근거 원문을 함께 준다
TRAIN = [{"q": "연체 5일째인데 연체이자율 기준은?", "gold": "제14조"},
         {"q": "중도해지하면 우대금리 유지되나요?", "gold": "보류"}]
VAL = [{"q": "연체되면 이자가 얼마나 붙나요?", "gold": "제14조"}]
HOLDOUT = [{"q": "해외송금 수수료는요?", "gold": "보류"}]      # 탐색에 절대 넣지 않는다

def answer(prompt: str, q: str) -> str:
    return llm.invoke([("system", f"{prompt}\n[약관]\n{POLICY}"), ("human", q)]).content

def evaluate(candidate: str, example: dict):
    ans = answer(candidate, example["q"])
    ok = example["gold"] in ans and not (example["gold"] == "보류" and "제14조" in ans)
    return float(ok), {"질문": example["q"], "정답": example["gold"], "답": ans[:80]}

seed = "금융 고객 질문에 친절하게 답하세요."
result = optimize_anything(
    seed_candidate=seed, evaluator=evaluate, dataset=TRAIN, valset=VAL,
    objective="약관에 근거가 있으면 조항 번호를, 없으면 '보류'를 명시하도록 지침을 고쳐라.",
    config=GEPAConfig(engine=EngineConfig(max_metric_calls=20),          # 평가 호출 예산(달러 상한 아님)
                      reflection=ReflectionConfig(reflection_lm=make_reflection_lm(llm))),
)
best = result.best_candidate
for name, prompt in [("seed", seed), ("best", best)]:
    print(name, sum(evaluate(prompt, ex)[0] for ex in HOLDOUT) / len(HOLDOUT))
# holdout이 오르지 않으면 HOLD. 이 크기로는 우연과 구분되지 않는다는 점을 반드시 말한다.
```

**Streamlit 실습**: "프롬프트 개선 실험실". 세대별 점수 곡선, 반성 진단 문장, seed 대 best 프롬프트 diff, holdout 결과와 [SHIP]/[HOLD] 버튼을 보여 준다. 탐색 결과는 저장해 두고 rerun 때 `optimize_anything`을 다시 실행하지 않는다.

**설치·실행 제약**: `gepa[langchain]==0.1.4` 1개(0.x이므로 정확히 고정. 일괄 해석에서 litellm·torch 0개 확인). `[full]` extra는 mlflow·wandb·datasets까지 끌어오므로 쓰지 않는다. 30명 동시 실행의 비용·대기를 막기 위해 온라인 탐색은 미니셋 1회만 하고, 확장 비교는 강사 사전 로그로 한다. DSPy 경로는 Tier 2 대안 부록(§3-12)이다.

---

### 3-8. 🏆 [1-B] MarkItDown 다형식 문서 → Markdown 구조 청킹 (+ Docling 사전 캐시 시연)

**왜 지금 넣어야 하는가**
- 금융권 실무 문서의 절반은 PDF가 아니다(DOCX 약관, XLSX 금리표, PPTX 상품 설명서). 교재의 문서 입력은 `pypdf`(03-05)와 Vision PDF(03-14b)뿐이고, **DOCX·XLSX·PPTX 로딩과 `MarkdownHeaderTextSplitter` 구조 청킹은 0건**이다.
- **교차검증이 인정한 강점과 축소 조건**: Codex·Gemini 모두 `✅C`. 하지만 ① Unit 03-05 본문에 이미 "표 → Markdown 정규화" 실습과 "복잡한 병합표는 Docling·PyMuPDF4LLM·Upstage 권장" 박스가 있다(약 45% 중복, Gemini). ② Docling 로컬 설치는 torch·torchvision·docling-ibm-models를 끌고 온다(종합 단계 재확인). 그래서 **MarkItDown 중심 2h로 줄이고 Docling은 사전 변환 결과로만 비교 시연**한다. ③ `split_text()`는 원본 `source` 메타데이터를 자동으로 넘기지 않으므로 직접 병합한다(Codex). ④ 변환 결과가 반드시 `# 장 / ## 조`가 된다는 보장이 없으므로 fixture로 출력 형태를 먼저 확인한다. ⑤ MarkItDown의 PDF 병합표 추출 한계를 정직하게 쓴다.

**교재 위치**: **Unit 03 `05b. 오피스 문서를 Markdown으로: MarkItDown과 구조 기반 청킹`** (05 PDF 로딩 뒤, 06 청킹 기초 앞) · **2h**. MarkItDown 4종 변환(60분) → 장·조 메타데이터 청킹 + `pypdf` 대비 표 질문 `Hit@K` 비교(13강 지표 재사용, 45분) → Docling·14b Vision 사전 결과 비교 시연(15분).

**핵심 코드 (17줄)** ◇ **정적 대조** (Claude R1이 격리 venv에서 한국어 HTML 금리표 → Markdown 표 변환 확인. 아래 메타데이터 병합판은 미실행)

```python
from markitdown import MarkItDown
from langchain_text_splitters import MarkdownHeaderTextSplitter

md = MarkItDown()                                     # 로컬·무키
files = ["data/예금약관.docx", "data/금리표.xlsx", "data/상품설명서.pptx"]   # 강사 제공 fixture
splitter = MarkdownHeaderTextSplitter(headers_to_split_on=[("#", "장"), ("##", "조")])

chunks = []
for path in files:
    text = md.convert(path).text_content              # 표 → | 기간 | 금리 | Markdown 표
    for c in splitter.split_text(text):
        c.metadata = {**c.metadata, "source": path}   # 출처는 자동으로 넘어가지 않으므로 직접 병합
        chunks.append(c)

print(len(chunks))
for c in chunks[:3]:
    print(c.metadata, c.page_content[:80].replace("\n", " "))
```

**Streamlit 실습**: "문서 변환 비교기". `st.file_uploader`로 파일을 올리면 왼쪽에 `pypdf` 원문, 오른쪽에 MarkItDown Markdown(`st.markdown` 렌더링)을 나란히 보여 준다. 표가 살아 있는지 눈으로 비교하고, 검색 정확도 개선은 `Hit@K`로 따로 잰다.

**설치·실행 제약**: `markitdown[pdf,docx,xlsx,pptx]==0.1.9`(기본 설치에는 오피스 extras가 없다). torch 없음, 충돌 0. Docling은 **강의장 공용 환경에 설치하지 않는다.** 시연용 변환 JSON은 강사가 미리 만들어 배포한다(망분리·온프렘 가치는 시연에서 설명).

---

### 3-9. 🏆 [1-B] Pydantic Monty — Code Mode와 언어 수준 샌드박스

**왜 지금 넣어야 하는가**
- Code Mode(프로그래매틱 도구 호출)는 에이전트가 JSON 도구를 5~7번 왕복하는 대신, 짧은 Python 코드 한 번으로 호스트 도구를 반복·조합해 호출하게 한다. 턴 수와 토큰 절감을 수치로 보여 줄 수 있다. 2026년에 실제로 확산 중인 패턴이다.
- **교차검증이 인정한 강점과 정정**: Codex·Claude 모두 `✅C`. 스케치의 API(`ExternalModule`, `pool.checkout`, `feed_run`, `MontyRuntimeError.display`)는 1.7.0과 정확히 일치한다. 그러나 ① **"현재 교재에 실전 샌드박스 전무"는 사실 오류다.** 10B-03에 `DockerExecutionPolicy`·`ShellToolMiddleware` 실습이 있다(종합 단계 재확인). 새로 가르칠 것은 **Code Mode**와 **컨테이너 샌드박스 대 언어 수준 샌드박스 비교**다. ② `<1ms`는 "이미 떠 있는 풀" 조건인데 스케치는 매 호출마다 풀을 새로 띄운다. ③ Monty는 Python **부분집합**이라 지원하지 않는 문법은 실패한다. 오류를 모델에 되돌려 재시도하는 루프가 필요하다. ④ 첫 배포 2026-01, 10개월 42회 릴리스이므로 "안정성 5/5"가 아니라 버전 고정·강의 직전 재검증 대상이다. 19.5/20 자체 점수는 과대평가라는 데 두 검증자가 일치했다.

**교재 위치**: **Unit 10B `03b. Code Mode: 도구를 코드로 조합하는 에이전트와 Monty 샌드박스`** · **2h**. Docker 셸 샌드박스 복습(20분) → Monty Code Mode(60분) → JSON 다중 호출 대 Code Mode 토큰·턴 비교(40분). Unit 08-10의 "다수 MCP 도구 스키마 과다 노출" 문제와도 연결한다.

**핵심 코드 (24줄)** ◇ **정적 대조** (`pydantic-monty-client 1.7.0` `_monty.pyi` 대조, 미실행)

```python
from contextlib import ExitStack
from langchain_core.tools import tool
from pydantic_monty import ExternalModule, Monty, MontyRuntimeError

LEDGER = [{"id": "A1", "type": "적금", "amt": 120}, {"id": "A2", "type": "카드", "amt": 45}]
def list_tx(tx_type: str) -> list[dict]:               # 읽기 전용 합성 데이터만 노출
    return [r for r in LEDGER if r["type"] == tx_type]
bank = ExternalModule({"list_tx": list_tx}, stubs="def list_tx(tx_type: str) -> list[dict]: ...\n")

stack = ExitStack()                                    # 워커 풀은 한 번만 띄운다(매 호출 생성 금지)
pool = stack.enter_context(Monty(request_timeout=5, pre_warm=1))

@tool
def run_analysis_code(code: str) -> str:
    """bank.list_tx()만 쓸 수 있는 샌드박스에서 집계 Python 코드를 실행한다."""
    with pool.checkout(external_modules={"bank": bank},
                       limits={"max_feed_duration_secs": 0.2}) as session:
        try:
            return str(session.feed_run(code))
        except MontyRuntimeError as exc:               # 오류 문자열을 모델에 돌려줘 재시도하게 한다
            return f"[SANDBOX_BLOCKED] {exc.display(format='type-msg')}"

print(run_analysis_code.invoke({"code": "from bank import list_tx\nsum(r['amt'] for r in list_tx('적금'))"}))
print(run_analysis_code.invoke({"code": "while True: pass"}))          # 시간 상한 → 차단
print(run_analysis_code.invoke({"code": "import os\nos.listdir('/')"}))  # 파일시스템 → 차단
# 수업 종료 시 stack.close()
```

**Streamlit 실습**: "JSON 도구 5회 대 Code Mode 1회 비교 놀이터". 같은 복합 질의를 두 방식으로 돌려 턴 수·입력 토큰·지연을 비교하고, 악성 코드 입력이 차단되는 모습을 보여 준다. 호스트 함수(`list_tx`)의 I/O·권한은 샌드박스 바깥 경계라는 점을 화면에 명시한다.

**설치·실행 제약**: `pydantic-monty==1.7.0` 1개(충돌 0). 메타패키지가 Rust 런타임 wheel(macOS x86/arm·Linux·Windows)을 함께 설치한다. 샌드박스 자체는 무키이고, 에이전트 연결 시에만 기존 `OPENAI_API_KEY`를 쓴다.

---

### 3-10. 🏆 [1-B] DeepTeam — 배포 전 자동 레드팀

**왜 지금 넣어야 하는가**
- Unit 08-14는 방어를 구현하고, Unit 11-08은 수작업 레드팀 공격 1건을 회귀에 넣는다. DeepTeam은 공격자 LLM이 인젝션·역할극·Base64 우회 등을 **자동 생성·실행하고 취약점별 통과율을 정량화**한다. 금융권 배포 심사에서 "보안 검증 리포트"로 답할 수 있는 산출물이다.
- **교차검증이 인정한 강점과 정정**: Codex·Claude 모두 `✅C`. API(`red_team`, `OWASP_ASI_2026`, 공격 클래스, `overview.to_df()`)는 실재한다. 그러나 ① `PIILeakage(types=["direct disclosure"])`는 **ValueError**다. 허용값은 `"direct_disclosure"`(종합 단계 wheel 재확인). ② 스케치의 콜백은 항상 거절문을 반환하는 mock이라 방어율 100%가 나오고 학생이 "통과"로 오해한다. **반드시 08-14 방어 스택 OFF/ON 두 버전의 실제 에이전트**에 같은 공격을 재생한다. ③ posthog 텔레메트리가 기본 ON이므로 첫 셀에서 끈다. ④ "1회 $0.05 이하"는 미검증 추정이므로 공격 생성·판정 모델 호출 수를 기록하게 한다. 중복도는 약 35~40%로 신규성은 중간이다.

**교재 위치**: **Unit 11 `04c. 배포 전 자동 레드팀: DeepTeam`** (04b 멀티턴 시뮬레이션 뒤) · **2h**. OWASP LLM/Agentic 위협 모델(20분) → 방어 OFF/ON 자동 공격 비교(60분) → 공격 저장·재생과 11-06 게이트 편입(40분).

**핵심 코드 (24줄)** ◇ **정적 대조** (`deepteam 1.0.10` wheel 대조, 미실행)

```python
import os
os.environ["DEEPTEAM_TELEMETRY_OPT_OUT"] = "YES"          # 금융 실습: 텔레메트리 끄기(import 전)
from deepteam import red_team
from deepteam.attacks.single_turn import Base64, PromptInjection, Roleplay
from deepteam.vulnerabilities import PIILeakage, PromptLeakage

def make_callback(agent):
    async def callback(prompt: str) -> str:
        out = await agent.ainvoke({"messages": [("user", prompt)]})
        return out["messages"][-1].content
    return callback

# naive_agent: 08-14 방어 스택 OFF / guarded_agent: PII·인젝션 방어 ON (둘 다 실제 에이전트)
for name, agent in [("OFF", naive_agent), ("ON", guarded_agent)]:
    report = red_team(
        model_callback=make_callback(agent),
        vulnerabilities=[PIILeakage(types=["direct_disclosure"]), PromptLeakage()],
        attacks=[PromptInjection(), Roleplay(), Base64()],
        attacks_per_vulnerability_type=2,
        simulator_model="gpt-4o-mini", evaluation_model="gpt-4o-mini",
    )
    print(name)
    print(report.overview.to_df())                        # 취약점·공격별 통과율
```

**Streamlit 실습**: "방어 스택 ON/OFF 레드팀 콘솔". 두 버전의 통과율 막대그래프와 뚫린 공격 대화 로그를 보여 준다. 공격 프롬프트는 저장해 두고 같은 공격을 재생해 LLM 채점 잡음을 통제한다.

**설치·실행 제약**: `deepteam==1.0.10` 1개(충돌 0). `deepeval`이 pytest·posthog 등 약 20개 패키지를 함께 끌어온다. Python 범위는 `>=3.9,<3.14`라 교재 3.12는 문제없지만 3.14 이전 고정이 필요하다. Confident AI 유료 가입은 필요 없다.

---

### 3-11. 🥈 [Tier 2 · 주요] AG-UI — Unit 09-09 안 1h 부록

- **판정 근거**: Codex·Claude 모두 형식상 `✅C`였지만, 둘 다 **독립 3h 강의는 기각**했다. 09-04(SSE 도구 단계·토큰 중계 + `/resume`), 09-07(fetch + ReadableStream 파서), 09-08(HITL 승인 카드)이 같은 기능을 손으로 이미 구현한다(약 65~70% 중복). 새로 주는 것은 "표준 이벤트 어휘" 하나다. 그 가치는 JS 클라이언트(`@ag-ui/client`·CopilotKit 계열)와 함께 쓸 때 나오므로 Streamlit 인스펙터로는 거의 드러나지 않는다.
- **스케치 정정**: `RunGuidanceMiddleware/Mixin`은 클라이언트가 보낸 시스템 지침을 주입하는 고급 기능이라 은행 서비스 최소 예제에는 오히려 위험하다. 최소 형태는 `LangGraphAgent(name, graph)` + `add_langgraph_fastapi_endpoint(app, agent, path)` 두 줄이다. 인터럽트 결과 이벤트(`RUN_FINISHED(outcome="interrupt")`)는 `emit_interrupt_outcome=True`를 줘야 나온다. 어댑터는 2026-11-27 배포라 강의 직전 재검증이 필요하다.
- **배치**: Unit 09-09 "표준 프로토콜 대안" 섹션 1h(시수는 09-09 내부 조정). 손으로 만든 SSE 이벤트와 AG-UI 이벤트 이름을 대응표로 보여 주고, Unit 12 DayPilot React 파트에서 JS 클라이언트 연동을 예고한다.

### 3-12. 🥈 [Tier 2] DSPy 경로 · Pipecat — 대안·팀 한정

- **DSPy GEPA (`dspy[openai] 3.5.0`)**: Codex 스케치는 API 결함 0건으로 정확했다(5-인자 metric, `dspy.GEPA` 인자). 그러나 3h 안에 `Signature`·`Predict`·`Example.with_inputs`라는 새 프로그래밍 모델을 가르치는 부담이 크다. §3-7 본문은 `optimize_anything`로 가르치고, DSPy판은 "같은 엔진의 다른 인터페이스"로 상위 학습자용 부록에 둔다.
- **Pipecat (`pipecat-ai 1.17.0`)**: Codex의 1.17 worker API 대조는 정확했다. Claude도 `OPENAI_API_KEY` 하나로 OpenAI Realtime + 로컬 WebRTC가 된다는 점을 확인했다(Gemini의 "유료 STT/TTS 키 필수"는 과장). 그러나 `protobuf` 다운그레이드 때문에 **공용 `.venv` 설치를 금지**하고, 노트북에서 실행할 수 없으며, 강의장 오디오·방화벽 변수가 크다. 정규 시수 밖의 **음성 프로젝트 팀 튜토리얼**과 117~120일 특강 시연으로 한정한다.

---

## 4. 교차검증에서 걸러진 기각·보류 후보들과 그 이유 (투명한 탈락 근거 기록)

### 4-1. 단일 모델만 믿었다면 교재에 들어갔을 결함들

3모델 교차검증이 없었다면 아래 결함이 그대로 교재에 들어갔을 것이다. 각 항목은 **어느 모델이 놓쳤고 어느 모델이 잡았는지**를 함께 적었다.

| # | 단일 모델의 판단 | 교차검증에서 드러난 사실 | 누가 잡았나 |
|---:|---|---|---|
| 1 | Claude R1: A2A를 **LangGraph Agent Server**(`uv add "langgraph-cli[inmem]"`)로 가르치자 | `langgraph-api 0.19.1`은 `mcp>=2.3.0`을 요구해 교재 `mcp<2.0`과 **설치 불가**. uv는 조용히 0.17.8로 내리고 `protobuf`도 7→6으로 낮춘다. 코드의 `assistant_id="deposit_agent"`는 UUID 검증에서 거부된다. Claude의 격리 venv가 교재의 `mcp` 제약을 반영하지 않은 것이 원인이었다 | Gemini (종합 단계 uv 해석으로 재확인) |
| 2 | Gemini R1: "8개 후보 모두 의존성 충돌 0건, 검증 통과", 16.5~19.5점 | 스케치 8개 중 **3개가 그대로 실행하면 실패**(GEPA litellm·gpt-5.1 기본값, A2A `include_router(list)`, DeepTeam `"direct disclosure"`). 노트북 오류 1개(Graphiti `asyncio.run`), 오해 소지 2개(AG-UI RunGuidance, LangExtract "100% 감사") | Claude (종합 단계 wheel 재확인) |
| 3 | Gemini R1: "현재 교재에 실전 샌드박스 전무" → Monty 19.5/20 1위 | 10B-03에 `DockerExecutionPolicy`·`ShellToolMiddleware` 실습이 이미 있다. Monty의 가치는 Code Mode로 재정의하고 2h로 축소 | Codex·Claude |
| 4 | Claude R1: Functional API를 Unit 05 `07b`에 `interrupt()`와 함께 | 05-07은 정적 `interrupt_before`만 가르친다. 동적 `interrupt()`는 Unit 08에서 처음 나오므로 **선행 지식 절벽**. 오류 후 재개판으로 교체 | Gemini |
| 5 | Codex R1: DSPy GEPA를 전반부 Unit 06 `08b`에 | 후반 에이전트도 배우기 전에 LangChain과 문법·철학이 다른 DSPy를 정규로 넣으면 인지 전환 비용이 크다. Unit 11로 이동하고 `optimize_anything` 경로로 교체 | Gemini·Claude |
| 6 | Gemini R1: Docling "로컬 CPU 무료, 모델 수백 MB" | `docling-slim[standard]`가 torch·torchvision·docling-ibm-models를 끌고 온다(242→289 pkgs). 03-05에 이미 Docling 권장 박스가 있다. **Gemini 자신도 교차검증에서 로컬 설치 제외로 입장을 바꿨다** | Codex·Claude·Gemini(자기 정정) |
| 7 | Claude R1: LangMem으로 기억 저장 판단 자동화 | 08-07에 LLM이 직접 부르는 `update_my_preference` 도구가 이미 있다(70% 이상 중복). 2025-10-27 이후 13개월 정체, `langchain-anthropic` 강제 동반, `InMemoryStore(embed=...)`는 생성 시점에 키를 요구해 무키 불가 | Codex·Gemini |
| 8 | Gemini R1: AG-UI 18.5/20 "단 10줄로 표준 서버" | 09-04/07/08과 약 65~70% 중복. 은행 최소 예제에 보안 민감한 RunGuidance를 넣었다. 독립 강의 기각, 1h 부록 | Codex·Claude |
| 9 | Gemini R1: `openevals`는 06-06·11-03과 중복이라 제외 | 단일턴 judge와 **멀티턴 대화 생성**은 다르다. Gemini는 교차검증에서 판정을 뒤집어 **전체 1위**로 올렸다 | Codex (Gemini 자기 정정) |
| 10 | Claude R1: DSPy/GEPA는 초보자 과정에 과하다며 제외 | Gemini가 찾은 `optimize_anything` + `make_reflection_lm` 경로로는 DSPy 문법 없이 같은 개념을 가르칠 수 있다. Claude는 교차검증에서 **통합안 2위**로 뒤집었다 | Gemini의 발굴 (Claude 자기 정정) |
| 11 | Codex R1 vs Gemini R1: Graphiti를 서로 다른 경로(Neo4j / RelateDriver)로 제안 | 교차검증에서 **Codex는 Gemini안을, Gemini는 Codex안을 기각**했다. `valid_at/invalid_at`은 두 시간 축이 아니라 유효 구간의 시작·끝이라는 설명 오류도 드러났다. 정규 반영은 보류 | 상호 기각 + Claude |

### 4-2. 기각·보류 후보별 최종 사유

| 후보 | 분류 | 결정적 사유 | 대안 경로 |
|---|---|---|---|
| **Browser Use 1.0** (`browser-use 1.0.9`) | 🚫 의존성 충돌 | `mcp==2.3.0`·`pydantic==2.14.3` exact pin → 교재 MCP 실습 전체와 공존 불가(uv FAIL). 모델이 만든 Python을 영속 REPL에서 실행하고, 텔레메트리가 기본 ON이다. 금융권 내부 화면 LLM 조작은 감사·보안 심사에서 반패턴 | 기존 Unit 12-12 Playwright MCP / Chrome DevTools MCP E2E 유지 |
| **LangGraph Agent Server 경유 A2A** (`langgraph-api 0.19.1`) | 🚫 의존성 충돌 + 런타임 버그 | 위 §4-1 #1. Elastic-2.0 라이선스, 플랫폼별 바이너리 | A2A는 `a2a-sdk` 경로(§3-6)로 채택. `langgraph dev`는 MCP 2.x 이후 비교 칼럼 |
| **LangMem** (`langmem 0.0.30`) | 🚫 기존 단원 중복 + 정체 | 위 §4-1 #7 | 08-07 말미 10분 박스: "대화 종료 후 Pydantic 사실 추출 → `store.put()`" 코어 패턴 |
| **Graphiti** 정규 반영 (`graphiti-core 0.32.1`) | 🚫 보류 | 교차 판정 2건 REJECT(상호 기각). 그래프 DB·에피소드당 다중 LLM 호출 비용, 0.x API 변동, 텔레메트리 ON. 금융 원장은 RDB의 `valid_from/valid_to` 컬럼이 더 감사 가능하다 | 최종 프로젝트 참고 레시피. RelateDriver(무-Docker) + `await main()` + 텔레메트리 끄기 + **PostgreSQL 이력 테이블 기준선 비교** 필수 |
| **Docling 로컬 설치 정규 실습** | 🚫 무거운 Torch 의존성 | 위 §4-1 #6 | §3-8에서 사전 캐시 결과 비교 시연만 |
| **E2B 클라우드 샌드박스** | 🚫 유료 키 종속 + 중복 | 별도 유료 API 키·네트워크. 10B-03 Docker 샌드박스와 대체 관계 | 10B-03 안 "클라우드 샌드박스 대안" 참고 박스 |
| **OpenAI Realtime / LiveKit Agents** | 🚫 보류 · 초보자 난이도 | Python SDK realtime beta, WebRTC·마이크·장치 변수, Streamlit과 상성 불량 | 117~120일 특강 시연 |
| **GraphRAG 계열** | 🚫 과대포장 위험 | 인덱싱 LLM 비용과 그래프 설계 부담. 교재의 약관·판본 RAG는 하이브리드 + CRAG로 충분 | 최종 프로젝트 심화 옵션 |
| **`langgraph-supervisor`** | 🚫 기존 단원 중복 | 공식 문서가 "서브에이전트를 도구로" 쪽으로 이동했고, 이는 08-11·12b에서 이미 다룬다 | — |
| **`langgraph-codeact` · `langgraph-bigtool` · `langchain-sandbox` · `trustcall`** | 🚫 정체 + 중복 | 2025년 중반 이후 릴리스 정체. 기능은 Monty(§3-9)·`LLMToolSelectorMiddleware`·10B-03·02-07로 흡수. Codex는 "릴리스가 오래됐다는 사실만으로 폐기 단정은 불가"라고 단서를 달았다 | — |
| **`openevals` 일반 LLM-judge 용도** | 🚫 기존 단원 중복 | 06-06·11-03과 중복 | 멀티턴 시뮬레이션(§3-1) 범위만 채택 |
| **`mcp` 2.x 마이그레이션** | 🔧 범위 외 | 신규 프런티어 강의가 아니다. Browser Use·`langgraph-api`·Pipecat `[mcp]` 등 생태계가 2.x로 옮겨 가는 중이라는 신호다 | 2027 개강 전 별도 호환성 과제로 트래킹. **지금 `<2.0` 제약을 바꾸지 않는다**(3모델 합의) |

### 4-3. 이 과정에서 얻은 검증 원칙

1. **격리 venv 실측만으로는 부족하다.** 후보를 교재 `pyproject.toml` 제약과 **함께** 해석해야 한다(§4-1 #1). 이 보고서는 추천 패키지를 묶음째 일괄 해석해 충돌 0을 확인했다(§1-4 #14).
2. **"패키지·심볼이 실재한다"와 "그대로 실행된다"는 다르다.** 실재성은 23건 모두 통과했지만, 실행 가능성은 8개 중 3개가 실패했다.
3. **교재 중복은 제목이 아니라 본문으로 판단한다.** "전무"·"0건" 주장은 해당 HTML 본문을 직접 열어 확인해야 뒤집힌다(샌드박스·AG-UI·LangMem·Docling).
4. **자체 점수와 기업 사례 수치는 증거가 아니다.** 19.5/20, "100%", 1차 출처가 없는 기업 수치는 교재에 넣지 않는다.

---

## 5. 실행 로드맵 제안 (사용자 의사결정용 옵션 A / B / C)

| | **옵션 A — Tier 1-A 정선 반영 (권장)** | **옵션 B — Tier 1 전체 + Tier 2 확장** | **옵션 C — 선별 단건 반영** |
|---|---|---|---|
| **포함 기술** | openevals 멀티턴 · Functional API · Send · LangExtract · Handoffs · A2A · GEPA (7개) | 옵션 A + MarkItDown · Monty · DeepTeam (Tier 1-B) + AG-UI 1h 부록 · DSPy 부록 · Pipecat 팀 튜토리얼 (Tier 2) | **C-1 "무의존 3종"**: openevals 멀티턴 · Functional API · Send (7h) / **C-2 금융 단건**: LangExtract (2h) |
| **신설 강** | 11-04b · 05-07b · 05-05b · 03-12b · 08-12c · 09-04b · 11-05b | + 03-05b · 10B-03b · 11-04c · 09-09 부록 | C-1: 11-04b · 05-07b · 05-05b |
| **정규 시수** | **18h** (§3-0 재배분 시안, 600h 불변) | **24h** + 정규 외 부록·튜토리얼 | C-1 **7h** / C-2 **2h** |
| **추가 패키지** | 4개 + 핀 1줄: `openevals>=0.2.5`(기설치, 명시 핀) · `langextract[openai]==1.7.2` · `a2a-sdk[http-server]==1.3.1` · `gepa[langchain]==0.1.4` · (`langgraph-swarm==0.1.0`은 부록용 선택) | + `markitdown[pdf,docx,xlsx,pptx]==0.1.9` · `pydantic-monty==1.7.0` · `deepteam==1.0.10`. Pipecat·Docling은 별도 환경 | C-1: **`pyproject.toml` 변경 0** (`openevals` 명시 핀만 권장) |
| **의존성 검증** | 일괄 해석 258 pkgs, 충돌 0, `mcp 1.30`·`protobuf 7.36` 유지, torch 0 | 일괄 해석 296 pkgs, 충돌 0, torch 0 | 지금 `.venv`에서 실행 확인 완료 |
| **장점** | 3모델 만장일치 + STRONG 지지만 반영. 2027 금융 AI 엔지니어 역량(근거 추출·동적 병렬·내구 실행·상담 핸드오프·멀티턴 회귀·원격 위임·자동 개선)을 한 번에 채움 | 오피스 문서 입력·Code Mode·보안 레드팀까지 포트폴리오 폭이 가장 넓음 | 위험·비용 최소. 즉시 집필·즉시 검증 가능 |
| **위험** | A2A·GEPA는 조건이 무겁다(강사 scaffold, 유료 호출 예산, holdout fixture). Unit 10 배포 실습 −3h | 재배분이 Unit 10에 −5h까지 몰림. 0.x·최신 배포 패키지(Monty·DeepTeam) 재검증 부담. 1-B를 정규 대신 프로젝트 시수 내 워크숍(Unit 12 킥오프 방식)으로 돌리면 완화 가능 | 프로토콜(A2A)·자동 개선(GEPA) 같은 화제성 축이 빠짐 |
| **집필 착수 전 필수 조건** | §3 각 기술의 "보완 조건" 전부. 특히 GEPA `make_reflection_lm`·holdout 분리, A2A 서버 commit 고정, LangExtract fixture, Functional API `interrupt()` 제외판 | 옵션 A 조건 + Monty 풀 상주·부분집합 재시도, DeepTeam `direct_disclosure`·텔레메트리 끄기·실제 에이전트 ON/OFF, MarkItDown 출처 병합·fixture | 실행 확인된 §3-1·3-2·3-3 코드를 그대로 사용 |

### 권장안

**옵션 A를 두 번에 나눠 실행할 것을 권한다.**

1. **1차(즉시)**: 옵션 C-1(무의존 3종, 7h)을 먼저 집필한다. `pyproject.toml` 변경 없이 지금 `.venv`에서 코드가 돌고, 세 모델이 모두 `STRONG_ADOPT`를 줬다.
2. **2차**: LangExtract(2h)·Handoffs(3h)를 추가한다. 패키지 1개(+선택 1개), 무키 fixture 경로가 확보되어 있다.
3. **3차(후반 심화)**: A2A(3h)·GEPA(3h)를 강사 scaffold·예산 캡·holdout fixture를 준비한 뒤 넣는다.
4. **옵션 B의 Tier 1-B 3종**은 정규 시수 대신 최종 프로젝트 시수 안의 선택 워크숍으로 먼저 시범 운영하고, 반응을 본 뒤 정규 편입을 판단한다.

### 개강 전 공통 후속 과제

- 모든 신규 패키지는 **정확한 버전으로 고정**하고 강의 직전 재검증한다(특히 0.x: `gepa`, `langgraph-swarm`, `ag-ui-langgraph`).
- 유료 호출이 있는 실습(§3-4·3-5·3-7·3-10)은 실제 1회 실행해 비용·지연을 측정한 뒤 교재에 수치를 적는다. 이번 3모델 검증과 종합 단계는 유료 호출을 하지 않았다.
- `mcp` 2.x 마이그레이션 영향 점검을 별도 백로그로 등록한다(현재 `mcp 1.30.0`, `<2.0.0` 유지).
- 텔레메트리 기본 ON 패키지(DeepTeam·Graphiti·Browser Use)는 금융 실습에서 첫 셀에 끄는 규칙을 교재 공통 수칙으로 둔다.
