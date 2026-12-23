# 후반부 교재 구성 및 실습 운영

현행 수업은 [구성 변경 계획](post-mid-reorganization.md), [시수와 평가 기준](curriculum.md#후반부-일반-수업--264시간), [웹 수업일별 목차](../web/post-mid/reading-guide.html)를 따른다. 자료 번호는 기존 링크와 저장한 진도를 보존하기 위해 유지한다.

## 운영 순서

1. **53~65일(104시간)**에는 에이전트를 상향식 4단계로 개발한다. 각 단원 `00강`은 코드 없이 왜 다음 엔지니어링 계층이 필요해졌는지 한계 벽(Failure Wall)만 짚는 무코드 개념 브리지로 시작한다.
   - `53~55일(Unit 07 · 24h)`: 5단계 진화 지도와 로컬 도구 루프, `create_agent` 미들웨어, 표준 `MCP` 서버·클라이언트 연동
   - `56~60일(Unit 08 · 40h)`: 컨텍스트 엔지니어링(MCP 노출 필터·`SKILL.md` 적시 로딩·단기 압축·`Store` 격리·`MP-10`)과 하네스 통제(읽기/쓰기 분리·HITL 승인·간접 인젝션/한국어 PII 방어)
   - `61~64일(Unit 09 · 32h)`: 루프 엔지니어링(`GEV` 독립 검증 루프·실행 궤적/외부 상태 단언)과 멀티에이전트 그래프(`Subagent` 격리·병렬 오케스트레이터·`Swarm`·`Supervisor`·`MP-11`)
   - `65일(Unit 10 · 8h)`: 앞선 5대 부품을 하나로 수렴시키는 통합 자율 하네스 `Deep Agents` 캡스톤(`CompositeBackend` 가상 FS·스킬·서브에이전트·HITL·`$0` 결정론 테스팅)
2. **66~72일(56시간)**에는 `Unit 11` PostgreSQL에 실행 결과를 안전하게 저장·롤백하고(24h), `Unit 12`에서 검색·답변·도구 호출 궤적과 DB 부수 효과를 정량 평가한다(32h).
3. **73~78일(48시간 · Unit 13)**에는 `pgvector`·`PostgresSaver` 영속화 위에서 FastAPI로 모델을 제공한다. 단일 JSON 응답(`POST /api/ask`)부터 상태·SSE 스트리밍·승인 재개·소유권 인증과 팀 간 API 계약 인수 테스트로 확장한다.
4. **79~85일(56시간 · Unit 14)**에는 Docker Compose, AWS EC2, 비동기 서비스 테스트와 운영 장애 회귀 검사를 진행하고 GitHub Actions 워크플로에서 배포 후보를 자동 판정하며 마친다.

화면 제작 과제는 `Unit 15 (Special)` 바이브 코딩 프로젝트 워크숍으로 분리한다. TypeSafe `Jev`(`09-01b·01c`), `MP-12`(`08-mp12`), `A2A`(`13-04b`), Pandas EDA(`10-04`), `GEPA`(`12-05b`)는 [부록 D](../web/appendix-d/index.html)에서 선택한다.

<details>
<summary>이전 집필 기록 · 개편 전 시수와 파일명 (수업에 사용하지 않음)</summary>

# 2027 한국경제신문 × 토스뱅크 LLM 개발자·엔지니어 과정 — 후반부(53~85일) 교재 집필 계획서

## 1. 후반부 커리큘럼 재정렬 배경 및 설계 원칙

### 1.1 기존 후반부(`69~80일`) 편성의 선후 의존성 역전 진단
후반부 일반 수업(`53~85일 · 264시간`) 집필에 앞서 기존 일차 배치를 실무 프로덕션 엔지니어링 흐름으로 검증한 결과, 다음 세 가지 선후 의존성 역전이 확인되었습니다.

1. **영속 메모리 전환 전 백엔드 API 구현의 불일치**: 기존 편성에서는 `FastAPI 비동기·스트리밍(69~70일)`을 배울 때 아직 `pgvector`·`PostgresSaver`(73일) 전환 이전이어서 인메모리 상태로 반쪽짜리 API를 먼저 짜야 했습니다.
2. **백엔드 클라우드 배포 후 프론트엔드 학습의 역순**: `AWS EC2 배포(74~75일)`와 `GitHub Actions CI/CD(76~77일)`를 끝낸 뒤에야 `웹 기초·브라우저 스트리밍 UI 연동(78~79일)`을 배워, 사용자 화면 없는 API만 먼저 클라우드에 올리는 역순이 발생했습니다.
3. **개편 예정 코딩 에이전트 실습의 분산 결합**: 도구·운영 방식 개편이 예정된 `Codex 실습(75~80일, 32시간)`이 배포·CI/CD·웹 수업 여러 일차에 섞여 있어 정규 에이전트 서비스 구축 흐름을 분절시켰습니다.

### 1.2 프로덕션 엔지니어링 순서 기반 재정렬 결과 (총시수 960시간 · 후반부 264시간 100% 보존)
전체 과정 시수(`120일 × 8시간 = 960시간`, 후반부 일반 수업 `264시간`)는 1시간의 오차도 없이 유지하면서, **컨텍스트 엔지니어링·거버넌스 에이전트(`Unit 07 · 53~65일`) → PostgreSQL·트랜잭션·비동기 데이터 계층(`Unit 08 · 66~68일`) → 영속 메모리·FastAPI·스트리밍 웹 풀스택 완성(`Unit 09 · 69~73일`) → Docker·AWS·CI/CD 배포 자동화(`Unit 10 · 74~79일`) → Deep Agents 하네스(`Unit 10B · 80일`) → 프로덕션 LLMOps·AgentEvals(`Unit 11 · 81~85일`)** 순으로 재정렬했습니다. 중간 프로젝트(43~52일) 검색 함수를 바로 다음 날(53일차) DB 설치 장벽 없이 에이전트 도구로 연결하고, 인메모리로 에이전트 두뇌·거버넌스를 완성한 직후 3일간(`66~68일`) 관계형 원장·트랜잭션·`AsyncConnectionPool`을 확립해 바로 다음 날인 `69일차(Unit 09)`의 `pgvector`·`AsyncPostgresSaver`·`FastAPI` 풀스택 서비스에 공백 없이 직결합니다.

| 단원 / 슬롯 | 운영 구간 | 시수 | 재정렬 후 핵심 역할과 선후 의존성 해소 | 교재 집필 여부 |
|---|---|---:|---|---|
| **Unit 07** | `53~65일` | `104시간` | 중간 프로젝트 검색 함수를 바로 다음 날 도구로 연결하고 무-DB 인메모리 정형 주문 원장 조회 도구와 결합(`02`강)한 뒤, 도구 루프·`ToolNode`·`create_agent`·미들웨어/조합 에이전틱 워크플로 5단계(16h) 위에서 **컨텍스트 엔지니어링 4대 축**(① `Skill` 10h · ② `Compaction & Store` 16h · ③ `MCP` 12h · ④ `Subagent` 11h + 조합 워크플로·핸드오프/Swarm 6h)과 **거버넌스 축**(① 무-DB `HumanInTheLoopMiddleware` HITL 11h · ② 인젝션 방어/`PIIMiddleware` 5h · `GEV`·타입 안전 계약 5h · ③ TypeSafe `Jev` 의사결정 모델 6h(`15b` 기초 3h · `15c` LangGraph·미들웨어 3h)) 및 무-DB 인메모리 `OrderLedger` 궤적·외부 상태 단언 기초(6h) 세분화 완성 | **집필 (`23편 HTML · 23 노트북(00 브리지 포함) · SVG 6종 · 실행 앱 5개`)** |
| **Unit 08** | `66~68일` | `24시간` | `Unit 07`에서 완성한 인메모리 에이전트를 바로 다음 날(`69일차 · Unit 09`) 실서비스로 영속화하기 직전 3일간 Docker 기반 로컬 PostgreSQL 위에서 관계형 스키마·SQL 조건/집계 조회(11h), 파라미터 바인딩·트랜잭션 원자성(8h), `psycopg3 AsyncConnectionPool`과 `@asynccontextmanager` 세션 수명 주기(5h) 확립 | **집필 (`7편 HTML · 6 노트북 · SVG 1종`)** |
| **Unit 09** | `69~73일` | `40시간` | `pgvector` 이관·`PostgresSaver`·`PostgresStore` 영속 메모리 전환(8h) 직후, `create_agent`·`HumanInTheLoopMiddleware`·`AsyncPostgresSaver`·`AsyncPostgresStore` 및 `@tool` 내부 원장 트랜잭션 기반 비동기 FastAPI·`/api/chat/stream` SSE·`/api/threads/{thread_id}/state`·`/api/threads/{thread_id}/resume`·`user_id ↔ thread_id` 권한 검증·A2A 원격 위임(16h)과 바닐라 HTML/CSS/JS 스트리밍·동적 승인 카드 UI(16h)를 연결해 **클라우드 배포 전 로컬 풀스택 웹 서비스를 완결** | **집필 (`11편 HTML · 10 노트북 · SVG 1종`)** |
| **Unit 10** | `74~79일` | `48시간` | 완성된 풀스택 서비스를 리눅스 네트워크 기초·`.dockerignore`·`Dockerfile`·`Docker Compose`·백업 복원(22h)으로 패키징하고, IAM·보안 그룹·AWS Budgets 과금 가드레일 기반 EC2 배포·런북(10h) 및 `pytest` 스모크 스위트·배포 게이트 CLI(`scripts/run_deploy_gate.py`) 기반 GitHub Actions CI/CD(`.github/workflows/care-agent-ci.yml`, 16h) 구축 | **집필 (`9편 HTML · 8 노트북 · SVG 1종`)** |
| **Unit 10B** | `80일` | `8시간` | `Unit 07` 컨텍스트 4대 축의 공식 상위 수렴인 `deepagents`(`create_deep_agent` · 무손실 가상 파일 시스템 오프로딩 · `CompositeBackend` · `FilesystemPermission` · `AGENTS.md`/`SKILL.md` 자율 코드 패치 · 멀티모달 차트 검수 · `interrupt_on` · $0 결정론적 단위 테스트) 완결 | **집필 (`4편 HTML · 3 노트북 · SVG 1종`)** |
| **Unit 11** | `81~85일` | `40시간` | OpenTelemetry(`gen_ai.*`)·실서비스 단일 Trace·5대 매니페스트(5h), 시점·개정판 `pgvector` RAG 3분리 평가(5h), `AgentEvals` 결정론/LLM-as-a-Judge 궤적·승인·DB 부수 효과 감사 및 멀티턴 시뮬레이션(12h), 파레토 비용 비교·GEPA 최적화·CI 배포 차단 게이트(10h), 카나리 모니터링·회귀 편입·`Holdout` 최종 승인(8h) | **집필 (`11편 HTML · 10 노트북 · SVG 1종`)** |
| **후반부 합계** | **`53~85일`** | **`264시간`** | **후반부 정규 수업 `264시간`(`Unit 07~11` · `Unit 10B` 포함) 보류 슬롯 0시간 100% 완결** | **웹 교재 `66편`(단원 `65` + 가이드 `1`) · 노트북 `60개` · SVG `11종`** |

---

## 2. 공통 실습 도메인 및 공유 인프라 명세 (`프레시마켓(FreshMarket) × TossPay 고객행복 에이전트 서비스`)

전반부(`Unit 03` · `05` · `06`)에서 구축한 **프레시마켓(FreshMarket) 새벽배송·일반택배 이용가이드 및 수수료 단가표 RAG 자산**을 버리지 않고 그대로 계승한 뒤, 여기에 **토스페이(TossPay) 주문·결제·환불·회수 티켓 원장(`Unit 07` 무-DB 인메모리 원장 → `Unit 08~11` PostgreSQL 관계형 원장)**을 결합한 **`프레시마켓(FreshMarket) × TossPay 고객행복 에이전트 서비스`** 단일 실무 도메인으로 `Unit 07`부터 `Unit 11`까지 일관되게 연결합니다.

| 계층 / 경로 | 구성 요소 및 테이블·파일 명세 | 연결 단원 및 교육적 검증 포인트 |
|---|---|---|
| **전반부 계승 문서·평가셋**<br />`data/docs/*.pdf`<br />`data/eval/*.json` | `freshmarket_p100_guide_v1.pdf`(구약관 7일 반품·밀봉 개봉 시 초기 불량 확인서 필수), `freshmarket_p100_guide_v2.pdf`(개정약관 14일 반품·3쪽 6시간 상온 방치 해동 제외 단서), `freshmarket_b200_guide_v2.pdf`(다회용 보냉백 미지원·보증 6개월), `freshmarket_p100_fee_and_chart_v2.pdf`(회수·재포장 수수료표 및 CS 차트), `rag_golden_dataset.json` | **Unit 07 · 09 · 11**: Retriever Tool 연동, Chroma → `pgvector` 이관 비교, 구약관/개정약관 판본·시행일 근거 평가 |
| **PostgreSQL 원장·가드레일**<br />`src/langchain_lecture/post_mid_db.py` | Docker `pgvector/pgvector:pg16`(로컬 포트 `15432`, 계정 `llm_student`, DB `tossbank_llm`), 단원·레슨별 격리 스키마(`care_u08_01~06`, `care_u09_01~08`, `care_u10_pytest`, `care_u11_*`), 4대 핵심 비즈니스 테이블(`customers`, `orders`, `service_tickets`, `thread_sessions`), `AsyncConnectionPool`, 한국어 PII 마스킹(`mask_korean_pii`), 간접 프롬프트 인젝션 정화(`sanitize_untrusted_data`) | **Unit 08 ~ 11 PostgreSQL 연동 공통** (`Unit 07`은 동일 시나리오의 무-DB 인메모리 원장으로 컨테이너 없이 즉시 실행): 정상 미개봉 반품(`ORD-2026-1001`, `68,000원`), 상온 방치 해동 유상 회수(`ORD-2026-1002`, `79,000원`), 구약관 밀봉 개봉 반품 불가(`ORD-2025-0401`, `45,000원`), 비신뢰 메모 인젝션 공격(`ORD-2026-1003`, `39,000원`), 미개봉 선물세트(`ORD-2026-1004`, `54,000원`) 시드 내장 |
| **온디맨드 업무 절차(SOP)**<br />`data/skills/*/SKILL.md` | `return-policy-check`(판본·밀봉 개봉별 반품 심사 및 원장 금액 승인 원칙), `cold-chain-thaw-policy`(신선도 보장 및 3쪽 상온 방치 해동 유상 회수 전환 규칙), `vip-compensation-sop`(고객 등급 검증 기반 VIP 케어 절차) | **Unit 07 (축 ① 적시 로딩)**: 상시 프롬프트에는 요약 메타데이터만 노출하고 트리거 조건 부합 시 본문을 적재해 입력 토큰 절감 대조 |
| **표준 외부 도구 서버**<br />`apps/unit-07/mcp_care_server.py` | 로컬 MCP 서버(MCPServer) `FreshMarketCareMCP`: `estimate_pickup_fee`, `check_ecobag_compatibility`, `get_customer_center_hours` | **Unit 07 (축 ③ 표준 연결) · Unit 11**: MCP 스키마 조회·예외 복구 및 다수 도구 연결 시 동적 필터링·Skill 결합 실습 |
| **풀스택 백엔드 & 웹 콘솔**<br />`apps/unit-09/care_agent_api.py`<br />`apps/unit-09/static/index.html` | FastAPI `lifespan` 비동기 풀과 `create_agent` · `HumanInTheLoopMiddleware` · `AsyncPostgresSaver` · `AsyncPostgresStore` 단일 표준 그래프(`deterministic` $0 모델과 `ChatOpenAI` 동일 그래프 구동 및 `@tool` 내부 PostgreSQL 트랜잭션), `X-User-Id` 인증(`401`) 및 `thread_id` 소유권 검증(`403`), `/api/chat/stream` SSE 스트리밍, `/api/threads/{thread_id}/state` 영속 체크포인트 복원, `/api/threads/{thread_id}/resume` HITL 재개(`decisions` 계약 · `409` 동시성 차단) + 바닐라 HTML·CSS·JS(`fetch` + `ReadableStream` · `HITLRequest` 동적 승인 카드) 콘솔 UI | **Unit 09 · 10 · 11**: 프레임워크 빌드 복잡도 없이 실시간 토큰·도구 이벤트·오류 배너·승인(Approve/Edit/Reject) 카드를 재시작·동시성 안전하게 풀스택 검증 |
| **컨테이너 · 배포 · CI 스위트**<br />`.dockerignore`<br />`.github/workflows/care-agent-ci.yml`<br />`deploy/unit-10/*`<br />`scripts/run_deploy_gate.py`<br />`tests/test_care_service_smoke.py` | 루트 `.dockerignore`, 비루트(`appuser`) `Dockerfile`, 멀티 컨테이너 `docker-compose.yml`(`db` Healthcheck + 볼륨 + `IMAGE_TAG` 기반 `api`), `.env.example`, 실동작 GitHub Actions 워크플로(`care-agent-ci.yml` 및 참조본 `ci-cd-workflow.yml`), 실전 배포 게이트 CLI(`run_deploy_gate.py`), 비동기 권한·인젝션·동시 HITL 원자성 `pytest` 스모크 스위트 | **Unit 10 · 11**: 로컬/클라우드 동일 컨테이너 재현성 확보 및 PR/푸시마다 세션 보안·원장 정합성·회귀 게이트 자동 차단 실행 |

---

## 3. 단원별 세분화 레슨 · 노트북 · SVG 다이어그램 구성 (`Unit 07 ~ Unit 11`)

전반부와 동일한 **초보자 맞춤형 집필 표준(`docs/html-authoring-guide.md`)** — 도입부 `💡 개념 먼저 잡기`, 4색 형광펜 하이라이트, `📥 입력 ↔ 📤 출력` 비교 카드, 실제 실행 출력(`.nb-output`) 첨부, 마지막 `🧪 직접 값을 바꿔 실험해 보기` 셀 — 을 100% 일관되게 유지합니다. 모든 세분화 강의 HTML 1편은 실행 검증된 `.ipynb` 노트북 1개와 1:1로 대응합니다.

### 3.1 Unit 07 · Function Calling · 컨텍스트 엔지니어링과 에이전트 설계 (`53~65일 · 104시간`)
- **산출물**: 웹 교재 **23편** (`web/post-mid/unit-07/index.html` 1편 + 세분화 강의 **22편**) · 실습 노트북 **23개** (`notebooks/unit-07/00_python_bridge.ipynb` 0h 워밍업 + 본 실습 **22개**, 전 노트북 DB 컨테이너 불필요 · `.env`만으로 즉시 실행) · 한국어 SVG **6종** (`unit07-context-engineering-4pillars.svg`, `unit07-skill-progressive-disclosure.svg`, `unit07-memory-compaction-store.svg`, `unit07-mcp-subagent-hitl.svg`, `unit07-middleware-hooks.svg`, `unit07-typesafe-jev-architecture.svg`) · 실행 앱 **5개** (`apps/unit-07/`: Streamlit 4 + MCPServer 1)

| 강의 | 웹 교재 파일 (`web/post-mid/unit-07/`) | 실제 강의 제목 (`<h1>`) | 대응 노트북 (`notebooks/unit-07/`) 및 앱/SVG | 시수 |
|---|---|---|---|---:|
| `00` | `index.html` | 프롬프트 엔지니어링을 넘어 컨텍스트 엔지니어링(Context Engineering)으로 | - (`unit07-context-engineering-4pillars.svg`) | - |
| `00b` | - *(자가 점검 워밍업 · 웹 페이지 없음)* | 후반부 파이썬 문법 브리지 6종 | `00_python_bridge.ipynb` *(DB·API 키 불필요)* | 0시간 |
| `01` | `01-function-calling-and-tool-loop.html` | Function Calling 원리와 수동 도구 실행 루프 | `01_function_calling_and_tool_loop.ipynb` | 4시간 |
| `02` | `02-retriever-tool-and-db-read-tools.html` | 프레시마켓 이용가이드 검색(Retriever Tool)과 정형 주문 원장 조회 도구 결합 | `02_retriever_tool_and_db_read_tools.ipynb` *(무-DB 인메모리 정형 원장 + Chroma 결합)* | 4시간 |
| `03` | `03-toolnode-and-create-agent.html` | 수동 루프 vs ToolNode 그래프 vs create_agent와 실행 정책 | `03_toolnode_and_create_agent.ipynb` (`apps/unit-07/01_agent_tool_memory_chat.py` · `unit07-middleware-hooks.svg`) | 4시간 |
| `03b` | `03b-agentic-workflows-5stages-with-create-agent.html` | create_agent와 미들웨어·조합으로 구현하는 에이전틱 워크플로 5단계 | `03b_agentic_workflows_5stages_with_create_agent.ipynb` | 4시간 |
| `04` | `04-skill-progressive-disclosure-basics.html` | [컨텍스트 축 ① 적시 로딩] SKILL.md 구조와 점진적 공개(Progressive Disclosure) | `04_skill_progressive_disclosure_basics.ipynb` (`unit07-skill-progressive-disclosure.svg`) | 5시간 |
| `05` | `05-skill-routing-and-token-budget.html` | [컨텍스트 축 ① 적시 로딩] 상시 적재(All-in-Prompt) vs 온디맨드 Skill의 토큰 예산·정확도 실측 | `05_skill_routing_and_token_budget.ipynb` | 5시간 |
| `06` | `06-short-term-compaction-trim-and-summary.html` | [컨텍스트 축 ② 수명 주기·압축] 단기 기억 압축(trim_messages · RemoveMessage · 대화 요약) | `06_short_term_compaction_trim_and_summary.ipynb` | 6시간 |
| `07` | `07-long-term-memory-store-and-namespaces.html` | [컨텍스트 축 ② 수명 주기·압축] 교차 스레드 장기 기억 LangGraph Store와 계층 네임스페이스 | `07_long_term_memory_store_and_namespaces.ipynb` (`unit07-memory-compaction-store.svg`) | 5시간 |
| `08` | `08-runtime-context-and-3step-isolation-test.html` | [컨텍스트 축 ② 수명 주기·압축] 런타임 동적 컨텍스트 주입과 3단계 기억 격리 검증 | `08_runtime_context_and_3step_isolation_test.ipynb` | 5시간 |
| `09` | `09-mcp-architecture-and-fastmcp-server.html` | [컨텍스트 축 ③ 표준 연결] MCP 프로토콜 구조와 로컬 MCP 서버(MCPServer) 구축·스키마 검사 | `09_mcp_architecture_and_fastmcp_server.ipynb` (`apps/unit-07/mcp_care_server.py`) | 6시간 |
| `10` | `10-mcp-client-and-tool-exposure-control.html` | [컨텍스트 축 ③ 표준 연결] MCP 클라이언트 예외 처리와 동적 도구 노출 제어 | `10_mcp_client_and_tool_exposure_control.ipynb` (`unit07-mcp-subagent-hitl.svg`) | 6시간 |
| `11` | `11-subagent-delegation-and-context-isolation.html` | [컨텍스트 축 ④ 컨텍스트 격리] 서브에이전트(Subagent) 위임과 컨텍스트 오염 차단 | `11_subagent_delegation_and_context_isolation.ipynb` | 6시간 |
| `12` | `12-single-vs-subagent-token-and-trace-audit.html` | [컨텍스트 축 ④ 컨텍스트 격리] 단일 에이전트 vs 서브에이전트 토큰·호출 기록 정량 대조 | `12_single_vs_subagent_token_and_trace_audit.ipynb` | 5시간 |
| `12b` | `12b-parallel-and-orchestrator-workflows.html` | [조합 워크플로] 병렬 조사와 서브에이전트 오케스트레이터 | `12b_parallel_and_orchestrator_workflows.ipynb` | 3시간 |
| `12c` | `12c-multi-agent-handoffs-and-swarm.html` | [조합 워크플로] 멀티에이전트 핸드오프와 Swarm 제어권 이양 | `12c_multi_agent_handoffs_and_swarm.ipynb` (`apps/unit-07/04_handoff_desk_chatbot.py`) | 3시간 |
| `13` | `13-read-write-separation-and-hitl-interrupt.html` | [거버넌스 ① HITL] 왜 사람 승인이 필요한가와 HumanInTheLoopMiddleware | `13_read_write_separation_and_hitl_interrupt.ipynb` (`unit07-mcp-subagent-hitl.svg`) | 7시간 |
| `13b` | `13b-hitl-streamlit-approval-chatbot.html` | [거버넌스 실습] Streamlit 승인·수정·반려 버튼형 HITL 챗봇 구현 | `13b_hitl_streamlit_approval_chatbot.ipynb` (`apps/unit-07/02_hitl_approval_chatbot.py`) | 4시간 |
| `14` | `14-indirect-prompt-injection-and-pii-guardrails.html` | [거버넌스 ② 보안] 간접 프롬프트 인젝션 방어와 PIIMiddleware 가드레일 | `14_indirect_prompt_injection_and_pii_guardrails.ipynb` | 5시간 |
| `15` | `15-gev-verification-and-typesafe-contracts.html` | [거버넌스 ② 검증] 자체 평가 함정 극복: GEV(Generator–Evaluator–Verification)와 타입 안전 도구 계약 | `15_gev_verification_and_typesafe_contracts.ipynb` | 5시간 |
| `15b` | `15b-typesafe-jev-basics-and-langchain-decisions.html` | [의사결정 모델 ① 기초] TypeSafe Jev란 무엇인가와 LangChain Decisions API 사용법 | `15b_typesafe_jev_basics_and_langchain_decisions.ipynb` (`src/langchain_lecture/jev_lab.py` · `unit07-typesafe-jev-architecture.svg`) | 3시간 |
| `15c` | `15c-typesafe-jev-langgraph-and-agent-middleware.html` | [의사결정 모델 ② 실전] LangGraph Jev 조건부 라우팅과 AutoMode · ModelRouter 미들웨어 | `15c_typesafe_jev_langgraph_and_agent_middleware.ipynb` (`apps/unit-07/03_jev_decision_playground.py`) | 3시간 |
| `16` | `16-agent-trajectory-and-state-assertion-intro.html` | 에이전트 실행 궤적(Trajectory) 점검과 외부 상태 단언(State Assertion) 기초 | `16_agent_trajectory_and_state_assertion_intro.ipynb` (무-DB 인메모리 `OrderLedger`) | 6시간 |

### 3.2 Unit 08 · PostgreSQL·트랜잭션과 비동기 Python 데이터 접근 (`66~68일 · 24시간`)
- **산출물**: 웹 교재 **7편** (`web/post-mid/unit-08/index.html` 1편 + 세분화 강의 **6편**) · 실습 노트북 **6개** (`notebooks/unit-08/*.ipynb`, 격리 스키마 `care_u08_01~06`) · 한국어 SVG **1종** (`unit08-postgres-tx-pool.svg`)

| 강의 | 웹 교재 파일 (`web/post-mid/unit-08/`) | 실제 강의 제목 (`<h1>`) | 대응 노트북 (`notebooks/unit-08/`) | 시수 |
|---|---|---|---|---:|
| `00` | `index.html` | 왜 에이전트에 관계형 DB와 트랜잭션이 필요할까? PostgreSQL 전체 지도 | - (`unit08-postgres-tx-pool.svg`) | - |
| `01` | `01-postgres-setup-and-relational-schema.html` | 로컬 PostgreSQL 컨테이너 연결과 관계형 스키마(PK · FK · CHECK) 설계 | `01_postgres_setup_and_relational_schema.ipynb` | 4시간 |
| `02` | `02-sql-select-where-order.html` | SELECT · WHERE · 정렬과 금융 금액(NUMERIC) · NULL 안전 필터링 | `02_sql_select_where_order.ipynb` | 3시간 |
| `03` | `03-sql-join-and-group-by.html` | JOIN 테이블 결합과 GROUP BY · HAVING 고객별 집계 | `03_sql_join_and_group_by.ipynb` | 4시간 |
| `04` | `04-dml-parameter-binding-and-sql-injection.html` | INSERT · UPDATE · DELETE 파라미터 바인딩과 SQL 인젝션 원천 차단 | `04_dml_parameter_binding_and_sql_injection.ipynb` | 4시간 |
| `05` | `05-transactions-commit-rollback-isolation.html` | 트랜잭션 원자성(COMMIT vs ROLLBACK)과 부분 변경 사고 복구 | `05_transactions_commit_rollback_isolation.ipynb` | 4시간 |
| `06` | `06-async-psycopg-pool-and-session-lifecycle.html` | 비동기 DB 커넥션 풀(psycopg3 AsyncConnectionPool)과 세션 수명 주기 | `06_async_psycopg_pool_and_session_lifecycle.ipynb` | 5시간 |

### 3.3 Unit 09 · 영속 메모리(pgvector · PostgresSaver) · FastAPI 백엔드 · 스트리밍 웹 UI (`69~73일 · 40시간`)
- **산출물**: 웹 교재 **10편** (`web/post-mid/unit-09/index.html` 1편 + 세분화 강의 **9편**) · 실습 노트북 **9개** (`notebooks/unit-09/*.ipynb`) · 한국어 SVG **1종** (`unit09-fastapi-sse-postgres-arch.svg`)

| 강의 | 웹 교재 파일 (`web/post-mid/unit-09/`) | 실제 강의 제목 (`<h1>`) | 대응 노트북 (`notebooks/unit-09/`) 및 풀스택 파일 | 시수 |
|---|---|---|---|---:|
| `00` | `index.html` | 영속 메모리 · FastAPI 백엔드 · 스트리밍 웹 UI 한눈에 보기 | - (`unit09-fastapi-sse-postgres-arch.svg`) | - |
| `01` | `01-pgvector-migration-and-chroma-comparison.html` | 전반부 매뉴얼의 pgvector 이관과 Chroma 기준선 대조 | `01_pgvector_migration_and_chroma_comparison.ipynb` | 4시간 |
| `02` | `02-postgressaver-and-postgresstore-persistence.html` | PostgresSaver · PostgresStore 영속 전환과 HumanInTheLoopMiddleware 재연결 복원 검증 | `02_postgressaver_and_postgresstore_persistence.ipynb` | 4시간 |
| `03` | `03-fastapi-async-lifespan-and-pydantic-contracts.html` | FastAPI 비동기 lifespan 커넥션 풀 공유와 Pydantic 입출력 계약 | `03_fastapi_async_lifespan_and_pydantic_contracts.ipynb` (`apps/unit-09/care_agent_api.py`) | 5시간 |
| `04` | `04-sse-streaming-and-hitl-resume-endpoints.html` | 에이전트 SSE 스트리밍(text/event-stream), 표준 HumanInTheLoopMiddleware /resume 및 듀얼 모드 검증 | `04_sse_streaming_and_hitl_resume_endpoints.ipynb` (`apps/unit-09/care_agent_api.py`) | 6시간 |
| `05` | `05-session-auth-and-thread-ownership-guard.html` | 인증 세션(user_id)↔thread_id 소유권 검증과 타인 스레드 가로채기 차단(403) | `05_session_auth_and_thread_ownership_guard.ipynb` (`apps/unit-09/care_agent_api.py`) | 5시간 |
| `06` | `06-web-dom-events-and-state-rendering.html` | 웹 프론트엔드 기초: HTML · CSS · JavaScript 이벤트와 ID 기반 상태 렌더링 | `06_web_dom_events_and_state_rendering.ipynb` (`apps/unit-09/static/index.html`) | 5시간 |
| `07` | `07-fetch-sse-stream-reader-and-error-ui.html` | 브라우저 fetch + ReadableStream 실시간 SSE 파서와 로딩·오류 처리 | `07_fetch_sse_stream_reader_and_error_ui.ipynb` | 5시간 |
| `08` | `08-hitl-approval-card-and-end-to-end-ui.html` | 통합 실습: HITLRequest 동적 승인 카드 · F5 새로고침 복원 · 풀스택 웹 콘솔 종단 검증 | `08_hitl_approval_card_and_end_to_end_ui.ipynb` (`apps/unit-09/*`, `unit09-fastapi-sse-postgres-arch.svg`) | 4시간 |
| `09` | `09-frontend-scope-and-project-boilerplate-guide.html` | 최종 프로젝트 프론트엔드 권장 범위와 스트리밍 보일러플레이트 활용 가이드 | `09_frontend_scope_and_project_boilerplate_guide.ipynb` (`apps/unit-09/static/index.html`) | 2시간 |

### 3.4 Unit 10 · 리눅스 · Docker · AWS 배포 자동화와 GitHub Actions CI/CD (`74~79일 · 48시간`)
- **산출물**: 웹 교재 **9편** (`web/post-mid/unit-10/index.html` 1편 + 세분화 강의 **8편**) · 실습 노트북 **8개** (`notebooks/unit-10/*.ipynb`) · 한국어 SVG **1종** (`unit10-docker-aws-cicd-pipeline.svg`)

| 강의 | 웹 교재 파일 (`web/post-mid/unit-10/`) | 실제 강의 제목 (`<h1>`) | 대응 노트북 (`notebooks/unit-10/`) 및 배포·CI 파일 | 시수 |
|---|---|---|---|---:|
| `00` | `index.html` | 로컬 풀스택에서 컨테이너 · AWS · CI/CD 자동 배포로 | - (`unit10-docker-aws-cicd-pipeline.svg`) | - |
| `01` | `01-linux-process-port-and-env-basics.html` | Docker 진입 전 리눅스·네트워크·환경 변수 기초 체력 | `01_linux_process_port_and_env_basics.ipynb` (`deploy/unit-10/.env.example`) | 5시간 |
| `02` | `02-dockerfile-layer-caching-and-api-image.html` | 레이어 캐시 · uv.lock 잠금 설치 · 보안을 지키는 FastAPI Dockerfile 설계 | `02_dockerfile_layer_caching_and_api_image.ipynb` (`deploy/unit-10/Dockerfile`, `.dockerignore`) | 5시간 |
| `03` | `03-docker-compose-api-postgres-and-volumes.html` | Docker Compose 멀티 컨테이너 · 내부 DNS(db:5432) · 영속 볼륨과 Healthcheck | `03_docker_compose_api_postgres_and_volumes.ipynb` (`deploy/unit-10/docker-compose.yml`) | 6시간 |
| `04` | `04-db-backup-restore-and-restart-drill.html` | 컨테이너 재시작·장애 대비 훈련: PostgreSQL 4대 원장 + PostgresSaver HITL 스냅샷 백업·복원 | `04_db_backup_restore_and_restart_drill.ipynb` | 6시간 |
| `05` | `05-aws-iam-security-group-and-billing-alarm.html` | AWS EC2 배포 선행 가드레일: IAM 최소 권한 · 보안 그룹 · 과금 알림(AWS Budgets) | `05_aws_iam_security_group_and_billing_alarm.ipynb` | 5시간 |
| `06` | `06-aws-ec2-deploy-reverse-proxy-and-runbook.html` | AWS EC2 배포 절차 · 리버스 프록시(Nginx) · 장애 복구 런북(Runbook) | `06_aws_ec2_deploy_reverse_proxy_and_runbook.ipynb` (`deploy/unit-10/docker-compose.yml`) | 5시간 |
| `07` | `07-pytest-api-and-agent-smoke-suite.html` | CI 자동화를 위한 pytest 비동기 API · HumanInTheLoopMiddleware · 동시성 스모크 스위트 | `07_pytest_api_and_agent_smoke_suite.ipynb` (`tests/test_care_service_smoke.py`) | 8시간 |
| `08` | `08-github-actions-cicd-and-deploy-gate.html` | GitHub Actions CI/CD 파이프라인과 실패 변경 배포 자동 차단 | `08_github_actions_cicd_and_deploy_gate.ipynb` (`.github/workflows/care-agent-ci.yml`, `deploy/unit-10/ci-cd-workflow.yml`, `scripts/run_deploy_gate.py`) | 8시간 |

### 3.5 Unit 11 · LangSmith 기반 서비스 LLMOps와 AgentEvals (`81~85일 · 40시간`)
- **산출물**: 웹 교재 **9편** (`web/post-mid/unit-11/index.html` 1편 + 세분화 강의 **8편**) · 실습 노트북 **8개** (`notebooks/unit-11/*.ipynb`) · 한국어 SVG **1종** (`unit11-service-llmops-agentevals.svg`)

| 강의 | 웹 교재 파일 (`web/post-mid/unit-11/`) | 실제 강의 제목 (`<h1>`) | 대응 노트북 (`notebooks/unit-11/`) 및 배포 게이트 CLI | 시수 |
|---|---|---|---|---:|
| `00` | `index.html` | 왜 에이전트 서비스에는 AgentEvals와 배포 차단 게이트가 필요할까? | - (`unit11-service-llmops-agentevals.svg`) | - |
| `01` | `01-service-end-to-end-trace-and-version-manifest.html` | 실서비스 End-to-End 단일 Trace와 5대 버전 매니페스트 | `01_service_end_to_end_trace_and_version_manifest.ipynb` | 5시간 |
| `02` | `02-production-rag-temporal-and-citation-eval.html` | 운영 RAG 심화 평가: 기준일·개정판 분기에서 검색·답변·인용 3분리 채점 | `02_production_rag_temporal_and_citation_eval.ipynb` | 5시간 |
| `03` | `03-agentevals-trajectory-match-modes.html` | AgentEvals ① 도구 호출 궤적 평가(strict · unordered · subset · superset)와 인자 정합성 | `03_agentevals_trajectory_match_modes.ipynb` | 6시간 |
| `04` | `04-approval-order-and-db-side-effect-audit.html` | AgentEvals ② HumanInTheLoopMiddleware 승인 선행과 PostgreSQL 부수 효과 교차 감사 | `04_approval_order_and_db_side_effect_audit.ipynb` | 6시간 |
| `05` | `05-cost-latency-quality-pareto-comparison.html` | 단일 변인 통제 기반 컨텍스트·도구 적재 파레토 비교 실험과 음성 대조군 검증 | `05_cost_latency_quality_pareto_comparison.ipynb` | 5시간 |
| `06` | `06-ci-regression-gate-and-deploy-blocker.html` | GitHub Actions 연동 실물 CI 배포 차단 게이트(scripts/run_deploy_gate.py)와 종료 코드 검증 | `06_ci_regression_gate_and_deploy_blocker.ipynb` (`scripts/run_deploy_gate.py`, `.github/workflows/care-agent-ci.yml`) | 5시간 |
| `07` | `07-canary-monitoring-and-feedback-collection.html` | 시험 배포(Canary/Staging) 모니터링: 지연 급증 · 도구 오류율 · 사용자 피드백 집계 | `07_canary_monitoring_and_feedback_collection.ipynb` | 4시간 |
| `08` | `08-production-incident-to-regression-loop.html` | 운영 실패 Trace 재현 → 원인 수리 → 회귀 데이터셋 영구 편입 → Holdout 최종 배포 승인 | `08_production_incident_to_regression_loop.ipynb` | 4시간 |

### 3.6 후반부 정규 한국어 SVG 개념 다이어그램 11종 명세 (`web/assets/images/` · `6 + 1 + 1 + 1 + 1 + 1 = 11`)
1. **Unit 07 (6종)**:
   - `unit07-context-engineering-4pillars.svg`: 컨텍스트 엔지니어링 4대 축(`① Skill 적시 로딩` · `② Compaction & Store 수명 주기` · `③ MCP 노출 제어` · `④ Subagent 컨텍스트 격리`) 통합 구조도
   - `unit07-middleware-hooks.svg`: `create_agent` 미들웨어 훅 생명주기(`@before_agent` · `@wrap_model_call` · `@wrap_tool_call` · `@after_model` · `@after_agent`) 실행 흐름도
   - `unit07-skill-progressive-disclosure.svg`: 상시 메타데이터 카탈로그와 `SKILL.md` 온디맨드 본문 적재(Progressive Disclosure) 비교도
   - `unit07-memory-compaction-store.svg`: 단기 스레드 압축(`trim_messages`·요약)과 스레드 간 사용자 계층 장기 기억(`Store` 네임스페이스) 동작 비교도
   - `unit07-mcp-subagent-hitl.svg`: MCPServer 최소 권한 도구 노출 · Subagent 문맥 격리 · Read 자동 실행(`False`)과 `HumanInTheLoopMiddleware`(`HITLRequest` · `Command(resume={"decisions": [...]})` 4대 결정 `approve/edit/reject/respond`) HITL 거버넌스 흐름도
   - `unit07-typesafe-jev-architecture.svg`: System 2(생성형 LLM) vs System 1(TypeSafe `Jev`: `Choice · Noul · Score · Box` 병렬 1패스) 비교와 ① `TypeSafeClassifier` · `ModelRouterMiddleware` · `AutoModeMiddleware`(원장 2차 방어) ② LangGraph `jev_triage` 조건부 분기(`confidence < 0.60` → `human_desk`)
2. **Unit 08 (1종)**:
   - `unit08-postgres-tx-pool.svg`: 관계형 테이블 외래키 구조(`customers`–`orders`–`service_tickets`–`thread_sessions`) · 트랜잭션 `ROLLBACK` 원자성 · `AsyncConnectionPool` 공유 아키텍처
3. **Unit 09 (1종)**:
   - `unit09-fastapi-sse-postgres-arch.svg`: 브라우저(`fetch` + `ReadableStream` SSE · `HITLRequest` 동적 승인 카드) ↔ FastAPI(`X-User-Id` · `thread_id` 소유권 검증 · `/api/chat/stream` · `/api/threads/{id}/state` · `/api/threads/{id}/resume`) ↔ PostgreSQL(4대 비즈니스 원장 + `HumanInTheLoopMiddleware` · `AsyncPostgresSaver` · `AsyncPostgresStore` 영속 체크포인트 및 `pgvector` 색인 확장) 풀스택 아키텍처
4. **Unit 10 (1종)**:
   - `unit10-docker-aws-cicd-pipeline.svg`: GitHub Actions CI/CD 테스트·빌드 게이트 · AWS EC2 보안/과금 가드레일 · `Docker Compose`(비루트 API + `pgvector` DB + `pgdata` 볼륨 + 백업 복원) 배포 파이프라인
5. **Unit 10B (1종)**:
   - `unit10b-deepagents-harness-arch.svg`: `create_deep_agent` 3계층 위계 · 가상 파일 시스템 무손실 컨텍스트 오프로딩 · `CompositeBackend` 라우팅 아키텍처
6. **Unit 11 (1종)**:
   - `unit11-service-llmops-agentevals.svg`: 실서비스 통합 Trace · 시점별 RAG + `AgentEvals` 경로/DB 부수 효과 3중 감사 · CI `DEPLOY / BLOCK` 회귀 차단 및 카나리 모니터링 환류 루프

---

## 4. 전·후반부 통합 교재 산출물 총계 요약 (`Unit 01 ~ Unit 11` · V13 실측 기준)

> 위 3.3~3.5절의 단원별 표는 초기 집필 계획 당시 기록을 기반으로 하며, 이후 추가된 강의(`07-03b` · `07-12b` · `07-13b`, `07` 파이썬 브리지 노트북 `00_python_bridge.ipynb`, V12.x의 `03-04b` · `07-15b` · `07-15c` 등)를 반영한 **V13 실측 총계**(프런티어 Tier 1-A 강의 7편 `03-12b` LangExtract · `05-05b` `Send` · `05-07b` Functional API · `07-12c` 핸드오프·Swarm · `09-04b` A2A · `11-04b` 멀티턴 시뮬레이션 · `11-05b` GEPA와 실행 앱 5종 추가 반영)는 아래 표가 기준입니다(`docs/reviews/v13-frontier-tier1a-qa-review.md`). 단원별 총 시수는 V13에서도 바뀌지 않았습니다.

| 구분 | 대상 구간 및 정규 시수 | 웹 교재 (`.html`) | 실행 노트북 (`.ipynb`) | 한국어 SVG (`.svg`) | 실행형 앱(`apps/` 총 24개) · 배포 구성 |
|---|---|---:|---:|---:|---|
| **전반부 (`pre-mid`)** | `1~42일 · 336시간`<br />(`Unit 01 ~ Unit 06`) | **93편**<br />*(포털 홈 `1` + 전반부 가이드 `1` + 단원 개요 `6` + 세분화 강의 `85`)* | **85개**<br />*(`U01` 15 · `U02` 13 · `U03` 21 · `U04` 11 · `U05` 15 · `U06` 10)* | **13종** | Streamlit 실습·챗봇·워크플로·HITL·평가 게이트 앱 **11개** (`apps/unit-02~06/*.py`: `U02` 4 · `U03` 3 · `U04` 1 · `U05` 2 · `U06` 1) |
| **후반부 정규 (`post-mid`)** | `53~85일 · 264시간`<br />(`Unit 07 ~ Unit 11`, `Unit 10B` 포함) | **66편**<br />*(후반부 가이드 `1` + 단원 페이지 `65`: `U07` 23 · `U08` 7 · `U09` 11 · `U10` 9 · `U10B` 4 · `U11` 11)* | **60개**<br />*(`U07` 23 · `U08` 6 · `U09` 10 · `U10` 8 · `U10B` 3 · `U11` 10)* | **11종**<br />*(`6+1+1+1+1+1`)* | Streamlit 앱 **8개** (`unit-07` 4 · `unit-09` 2 · `unit-10b` 1 · `unit-11` 1) + Python 서버 앱 **4개** (`apps/unit-07/mcp_care_server.py`, `apps/unit-09/care_agent_api.py` · `care_agent_api_lite.py` · `a2a_shipping_server.py` + `static/` 콘솔·HTML/JS 실습 2종), Docker Compose·CI/CD·배포 게이트·스모크 테스트 **1식** |
| **정규 전·후반부 합계** | **정규 교재 `600시간` 100% 완결**<br />*(일반 수업 `600h` 전 구간 · 팀 프로젝트 제외)* | **159편**<br />*(단원 `156` + 홈/가이드 `3`)* | **145개** | **24종** | **정규 실행 앱 23개** (`Streamlit 19 + MCPServer 1 + FastAPI 2 + A2A 1`) |
| **스페셜 브리지 포함 총계** | **`Unit 12 (Special)` 13강 포함**<br />*(`43일차` 기초 + `86~87일차` 심화)* | **총 172페이지**<br />*(단원 `169` + 홈/가이드 `3`)* | **145개** | **26종** | **전체 실행 앱 24개** (위 23개 + `apps/daypilot/` 풀스택 앱 1개) |

</details>
