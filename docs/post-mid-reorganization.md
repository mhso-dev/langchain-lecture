# 후반부 커리큘럼 재정렬 아키텍처 및 작업 종합 문서 (`Unit 07 ~ Unit 15`)

## 1. 재편 배경과 핵심 설계 원칙

1. **상향식(Bottom-Up) 에이전트 엔지니어링 5단계 진화 서사 확립 (`53~65일차 · 13일 · 정규 104.0시간`)**
   - 전반부(`Unit 01~06 · 1~42일 · 336.0h`)에서 프롬프트 계약, 하이브리드·멀티모달 RAG, 기초 `StateGraph`를 마친 수강생이 후반부 진입 직후 **왜 현대 에이전트 기술이 `Prompt → 도구·MCP → Context → Harness → Loop → Graph(Multi-Agent) → 통합 하네스(Deep Agents)` 순서로 발전해 왔는지** 앞 단계의 **한계 벽(Failure Wall)** 인과관계로 체득하도록 재정렬했습니다.
   - 고수준 배터리 내장 프레임워크인 **`Deep Agents(create_deep_agent)`**는 바닥 부품을 배우기 전(구 56일차)에 먼저 쓰면 내부 원리가 가려지는 블랙박스가 되므로, `Unit 07~09`에서 모든 핵심 부품을 직접 구현한 직후인 **에이전트 트랙 맨 마지막(`65일차 · Unit 10`) 통합 캡스톤**으로 배치했습니다.
2. **중복 토이 실습 폐기 및 각 단원 `00강(index.html)` 무코드 개념 브리지 일원화**
   - 전반부 및 본선 실습과 겹치던 별도 토이 주피터 노트북을 두지 않고, `Unit 07`~`Unit 10` 각 단원의 **`00강(index.html)`**을 **코드 없는(No-Code) 개념·아키텍처 진화 브리지**(한국어 애니메이션 SVG 7종 + 한계 벽 진단표 + 일차별 시간표 + A4 1페이지 단원 치트시트)로 구성했습니다.
   - 모든 코드 실습은 검증된 실전 노트북(`01~0N`, 미니 프로젝트 `MP-10`·`MP-11` 식별자 유지)으로 일원화하고 단원 내부 번호를 `01`부터 순차 재부여했습니다.
3. **후반부 실서비스 구간(`66~85일차 · 160.0시간`) 및 전체 정규 시수(`600.0시간`) 100% 보존**
   - `Unit 11 PostgreSQL(66~68일 · 24h)` → `Unit 12 평가(69~72일 · 32h)` → `Unit 13 FastAPI(73~78일 · 48h)` → `Unit 14 운영·배포·CI/CD(79~85일 · 56h)` 및 `Unit 15 Special(43일 · 86~87일 · 별도 24h)`은 일차·시수·단원 번호 변동 없이 그대로 이어집니다.

---

## 2. 후반부 전체 단원 편성 및 시수 정산표 (`53~85일 · 정규 264.0h` + `Unit 15 별도 24.0h`)

| 공개 단원 | 단원명 | 일차 | 정규 시수 | 구성 및 이전 위치 요약 |
|---|---|---|---:|---|
| **Unit 07** | 에이전트 진화 지도와 도구·MCP 연결 | `53~55일` (3일) | **24.0h** | 무코드 5단계 진화 지도(`00강`) + 도구·`create_agent`·미들웨어(`01~05`, 구 `07-01~03b`) + 표준 `MCP` 서버·상용 4종 연동(`06~07`, 구 `10-09·09b`) |
| **Unit 08** | 컨텍스트 엔지니어링과 하네스 통제 | `56~60일` (5일) | **40.0h** | 무코드 브리지(`00강`) + **섹션 1 Context**(`01~06 · MP-10`, 구 `10-10·04~08·mp10`) + **섹션 2 Harness**(`07~09`, 구 `10-13·13b·14`; 부록 D `mp12`) |
| **Unit 09** | 루프 엔지니어링과 멀티에이전트 그래프 | `61~64일` (4일) | **32.0h** | 무코드 브리지(`00강`) + **섹션 1 Loop**(`01~02`, 구 `10-15·16`; 부록 D `01b·01c`) + **섹션 2 Graph**(`03~07 · MP-11`, 구 `10-11~12d·mp11`) |
| **Unit 10** | Deep Agents 통합 자율 에이전트 캡스톤 | `65일` (1일) | **8.0h** | 무코드 5대 기법 수렴 지도·선택 매트릭스(`00강`) + 가상 FS·스킬·서브에이전트·HITL·`$0` 테스팅(`01~03`, 구 `09/10B-01~03`; 부록 D `04`) |
| **Unit 11** | PostgreSQL과 비동기 데이터 접근 | `66~68일` (3일) | **24.0h** | 관계형 스키마·SQL·바인딩·트랜잭션·`AsyncConnectionPool`·읽기 전용 Text-to-SQL (`00~07`, 구 `Unit 08`) |
| **Unit 12** | 모델·검색·도구 평가 | `69~72일` (4일) | **32.0h** | 단일 Trace·시점 RAG 3분리·`AgentEvals` 궤적/승인/시뮬레이션·파레토·`MP-14` (`00~05 · mp14`, 구 `Unit 11`; 부록 D `05b` GEPA) |
| **Unit 13** | FastAPI 모델 서비스 | `73~78일` (6일) | **48.0h** | `pgvector`·`PostgresSaver`·`POST /api/ask`·SSE 스트리밍·`/resume`·소유권 403·계약 인수·`MP-13` (`00~07 · mp13`, 구 `Unit 09`; 부록 D `04b` A2A) |
| **Unit 14** | 운영과 배포, 모니터링과 회귀 검사, CI/CD | `79~85일` (7일) | **56.0h** | 리눅스·Dockerfile·Compose·백업·AWS EC2·pytest·카나리·사고 회귀·GitHub Actions (`00~11`, 구 `Unit 10` + `Unit 11-06~08`) |
| **Unit 15** | 실전 바이브 코딩 & 에이전틱 공학 (Special) | `43일`, `86~87일` | **별도 24.0h** | 중간 프로젝트 킥오프(`00~04`, 8h) + 최종 프로젝트 `DayPilot` 풀스택 워크숍(`05~12`, 16h) + 화면 실습 선택 4편(`ui-06~09`, 구 `Unit 12`) |
| **합계** | 전반 `336.0h` + 후반 `264.0h` | `75일 × 8.0h` | **600.0h** | 일일 정규 `8.0h` 초과일 **0일** (`scripts/check_schedule_budget.py` 자동 검증 통과) |

---

## 3. 에이전트 개발 트랙(`Unit 07 ~ Unit 10`) 상세 파일 이관 매핑표

| 신규 단원·차시 | 신규 웹 교재 경로 (`web/post-mid/...`) | 신규 노트북 (`notebooks[-student]/...`) | 일차 · 정규 시수 | 이전 경로 / 구 번호 |
|---|---|---|---:|---|
| **07-00** | `unit-07/index.html` | *(무코드 진화 지도 · 선택 `00_python_bridge.ipynb`)* | `53~55일` · `0h` | `unit-07/index.html` (전면 재집필) |
| **07-01** | `unit-07/01-function-calling-and-tool-loop.html` | `unit-07/01_function_calling_and_tool_loop.ipynb` | `53일` · `4h` | `07-01` (유지) |
| **07-02** | `unit-07/02-retriever-tool-and-db-read-tools.html` | `unit-07/02_retriever_tool_and_db_read_tools.ipynb` | `53일` · `4h` | `07-02` (유지) |
| **07-03** | `unit-07/03-toolnode-and-create-agent.html` | `unit-07/03_toolnode_and_create_agent.ipynb` | `54일` · `3h` | `07-03` (유지) |
| **07-04** | `unit-07/04-middleware-lifecycle-and-prebuilt.html` | `unit-07/04_middleware_lifecycle_and_prebuilt.ipynb` | `54일` · `1h` (+심화 1h) | 구 `07-03a2` |
| **07-05** | `unit-07/05-agentic-workflows-5stages-with-create-agent.html` | `unit-07/05_agentic_workflows_5stages_with_create_agent.ipynb` | `54일` · `4h` | 구 `07-03b` |
| **07-06** | `unit-07/06-mcp-architecture-and-fastmcp-server.html` | `unit-07/06_mcp_architecture_and_fastmcp_server.ipynb` | `55일` · `6h` | 구 `07-09` / `10-09` |
| **07-07** | `unit-07/07-commercial-mcp-servers-with-langgraph.html` | `unit-07/07_commercial_mcp_servers_with_langgraph.ipynb` | `55일` · `2h` (+심화 1h) | 구 `07-09b` / `10-09b` |
| **08-00** | `unit-08/index.html` | *(무코드 Context·Harness 브리지)* | `56~60일` · `0h` | 신규 무코드 브리지 |
| **08-01** | `unit-08/01-mcp-client-and-tool-exposure-control.html` | `unit-08/01_mcp_client_and_tool_exposure_control.ipynb` | `56일` · `6h` | 구 `07-10` / `10-10` |
| **08-02** | `unit-08/02-skill-progressive-disclosure-basics.html` | `unit-08/02_skill_progressive_disclosure_basics.ipynb` | `56~57일` · `3h` | 구 `07-04` / `10-04` |
| **08-03** | `unit-08/03-skill-routing-and-token-budget.html` | `unit-08/03_skill_routing_and_token_budget.ipynb` | `57일` · `3h` | 구 `07-05` / `10-05` |
| **08-04** | `unit-08/04-short-term-compaction-trim-and-summary.html` | `unit-08/04_short_term_compaction_trim_and_summary.ipynb` | `57일` · `4h` | 구 `07-06` / `10-06` |
| **08-05** | `unit-08/05-long-term-memory-store-and-namespaces.html` | `unit-08/05_long_term_memory_store_and_namespaces.ipynb` | `58일` · `3h` | 구 `07-07` / `10-07` |
| **08-06** | `unit-08/06-runtime-context-and-3step-isolation-test.html` | `unit-08/06_runtime_context_and_3step_isolation_test.ipynb` | `58일` · `3h` | 구 `07-08` / `10-08` |
| **MP-10** | `unit-08/mp10-vip-concierge-skill-and-semantic-memory.html` | `unit-08/mp10_vip_concierge_skill_and_semantic_memory.ipynb` | `58일` · `2h` | 구 `07-mp10` / `10-mp10` |
| **08-07** | `unit-08/07-read-write-separation-and-hitl-interrupt.html` | `unit-08/07_read_write_separation_and_hitl_interrupt.ipynb` | `59일` · `6h` | 구 `07-13` / `10-13` |
| **08-08** | `unit-08/08-hitl-streamlit-approval-chatbot.html` | `unit-08/08_hitl_streamlit_approval_chatbot.ipynb` | `59일` · `2h` | 구 `07-13b` / `10-13b` |
| **08-09** | `unit-08/09-indirect-prompt-injection-and-pii-guardrails.html` | `unit-08/09_indirect_prompt_injection_and_pii_guardrails.ipynb` | `60일` · `8h` | 구 `07-14` / `10-14` |
| **MP-12** | `unit-08/mp12-pii-guardrail-and-hitl-approval-desk.html` | `unit-08/mp12_pii_guardrail_and_hitl_approval_desk.ipynb` | 부록 D (선택) | 구 `07-mp12` / `10-mp12` |
| **09-00** | `unit-09/index.html` | *(무코드 Loop·Graph 브리지)* | `61~64일` · `0h` | 신규 무코드 브리지 |
| **09-01** | `unit-09/01-gev-verification-and-typesafe-contracts.html` | `unit-09/01_gev_verification_and_typesafe_contracts.ipynb` | `61일` · `6h` | 구 `07-15` / `10-15` |
| **09-01b** | `unit-09/01b-typesafe-jev-basics-and-langchain-decisions.html` | `unit-09/01b_typesafe_jev_basics_and_langchain_decisions.ipynb` | 부록 D (선택) | 구 `07-15b` / `10-15b` |
| **09-01c** | `unit-09/01c-typesafe-jev-langgraph-and-agent-middleware.html` | `unit-09/01c_typesafe_jev_langgraph_and_agent_middleware.ipynb` | 부록 D (선택) | 구 `07-15c` / `10-15c` |
| **09-02** | `unit-09/02-agent-trajectory-and-state-assertion-intro.html` | `unit-09/02_agent_trajectory_and_state_assertion_intro.ipynb` | `61~62일` · `6h` | 구 `07-16` / `10-16` |
| **09-03** | `unit-09/03-subagent-delegation-and-context-isolation.html` | `unit-09/03_subagent_delegation_and_context_isolation.ipynb` | `62~63일` · `6h` | 구 `07-11` / `10-11` |
| **09-04** | `unit-09/04-single-vs-subagent-token-and-trace-audit.html` | `unit-09/04_single_vs_subagent_token_and_trace_audit.ipynb` | `63일` · `4h` | 구 `07-12` / `10-12` |
| **09-05** | `unit-09/05-parallel-and-orchestrator-workflows.html` | `unit-09/05_parallel_and_orchestrator_workflows.ipynb` | `63일` · `2h` (+심화 1h) | 구 `07-12b` / `10-12b` |
| **09-06** | `unit-09/06-multi-agent-handoffs-and-swarm.html` | `unit-09/06_multi_agent_handoffs_and_swarm.ipynb` | `64일` · `4h` | 구 `07-12c` / `10-12c` |
| **09-07** | `unit-09/07-supervisor-and-hierarchical-agent-teams.html` | `unit-09/07_supervisor_and_hierarchical_agent_teams.ipynb` | `64일` · `2h` (+심화 1h) | 구 `07-12d` / `10-12d` |
| **MP-11** | `unit-09/mp11-mcp-multi-agent-research-team.html` | `unit-09/mp11_mcp_multi_agent_research_team.ipynb` | `64일` · `2h` | 구 `07-mp11` / `10-mp11` |
| **10-00** | `unit-10/index.html` | *(무코드 Deep Agents 수렴 지도 & 선택 매트릭스)* | `65일` · `0h` | 구 `unit-10b/index.html` (전면 재집필) |
| **10-01** | `unit-10/01-deep-agents-virtual-fs-and-composite-backend.html` | `unit-10/01_deep_agents_virtual_fs_and_composite_backend.ipynb` | `65일` · `2h` | 구 `unit-10b/01` / `unit-09/01` |
| **10-02** | `unit-10/02-coding-and-analysis-harness-skills-subagents.html` | `unit-10/02_coding_and_analysis_harness_skills_subagents.ipynb` | `65일` · `3h` | 구 `unit-10b/02` / `unit-09/02` |
| **10-03** | `unit-10/03-harness-guardrails-hitl-and-deterministic-testing.html` | `unit-10/03_harness_guardrails_hitl_and_deterministic_testing.ipynb` | `65일` · `3h` | 구 `unit-10b/03` / `unit-09/03` |
| **10-04** | `unit-10/04-pandas-eda-data-analysis-agent.html` | `unit-10/04_pandas_eda_data_analysis_agent.ipynb` | 부록 D (선택) | 구 `unit-10b/04` / `unit-09/04` |

*(참고: 심화 도전용 노트북 `notebooks-challenge/unit-07..14/` 63개 파일도 모두 동일한 단원·차시 파일명으로 1:1 동기화되어 있습니다.)*

---

## 4. 실행 경로 호환성 및 레거시 리다이렉트 정책

- **실행 앱·배포·별책 폴더명 유지**: 터미널 실행 명령과 CI 워크플로의 하위 호환성을 위해 `apps/unit-07/`, `apps/unit-09/`, `apps/unit-10b/`, `apps/unit-11/`, `apps/daypilot/`, `deploy/unit-10/`, `web/practice-book/post/*` 폴더 경로는 그대로 유지합니다.
- **북마크 및 완료 진도 자동 이관**:
  - 정적 배포 리다이렉트(`vercel.json`)가 구 경로(`/post-mid/unit-07/04..16*`, `/post-mid/unit-08/01-postgres..`, `/post-mid/unit-09/01-pgvector..`, `/post-mid/unit-10b/*` 및 대응 `/slides/...`)를 최종 경로로 안전하게 연결합니다.
  - 클라이언트 사이드(`web/assets/js/app.js`의 `moved` 매핑)가 기존 수강생 브라우저 `localStorage`의 완료 체크 기록을 신규 경로로 자동 이관합니다.

---

## 5. 두 반(LLM반 ↔ 풀스택반) 연동 기준

- **LLM반 인수 책임**: 배포 주소, OpenAPI 문서, 인증 방식, 요청 예시와 오류 처리 계약을 전달합니다. 모델 제공자 키(`OPENAI_API_KEY`)는 모델 서버에만 두고, 호출 서버용 토큰(`MODEL_API_TOKEN`)은 실습 파일과 분리해 전달합니다.
- **풀스택반 연동 방식**: 사용자 화면과 서비스 백엔드를 맡으며, 백엔드에서 모델 API를 호출하고 요청 번호로 결과를 대조합니다. 합동 일정 전에는 동료가 독립된 HTTP 클라이언트로 같은 절차를 재현합니다.
- **단계별 검증 마일스톤**: `74일차(13-03a)` 단일 질문 JSON 응답 → `77일차(13-07)` 문서 기반 정상·오류 응답 독립 재현 → `82일차(14-06)` 클라우드 배포 주소 검증 → `85일차(14-11)` GitHub Actions 배포 후보 판정. 화면 캡처나 UI 완성도는 LLM반 필수 평가 항목에서 제외하며, 모의 엔진(`$0`)과 실제 모델 호출 결과를 명확히 구분해 기록합니다.
