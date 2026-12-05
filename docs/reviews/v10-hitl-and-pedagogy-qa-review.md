Verdict: PASS

# V10 HITL 아키텍처 & 문법 우선(Syntax-First) 개편 — 전수 독립 QA 감사 및 Round 2 재검증 보고서

- **1차 전수 감사 일시 (Round 1)**: `2026-11-29T02:51:00+09:00` (`Verdict: FAIL` — `P0: 0건 / P1: 3건 / P2: 0건`)
- **2차 독립 재검증 일시 (Round 2)**: `2026-11-29T03:10:00+09:00` (**`Verdict: PASS` — `P0: 0건 / P1: 0건 / P2: 0건`**)
- **감사 범위**: `/Users/mhso/working/lecture/langchain-lecture` 전수 (`160` HTML 페이지 · `132` 실행 노트북 · `24` SVG · `src/` · `apps/` · `tests/` · `scripts/` · `docs/` · `pyproject.toml` · `uv.lock`)
- **감사 방식**: 100% 읽기 전용(Read-Only) 독립 전수 검증 (Round 1 및 Round 2 각각 감사 전후 보호 소스 `414`개 파일 SHA-256 대조 결과 수정 `0`바이트 · 하위 작업자 미사용 · 임시 PostgreSQL 스키마 및 외부 스크래치 스크립트 전량 삭제 완료)
- **최종 결함 집계**: **`P0: 0건 / P1: 0건 / P2: 0건`**

---

## 0. 총평 요약 (Executive Summary)

1. **Round 1 전수 감사 요약**: `160`개 HTML, `132`개 노트북(`916`개 코드 셀), `apps/`, `src/`, `tests/`, `scripts/` 및 4대 자동화 회귀 스위트를 전수 검증한 결과, 핵심 코드·노트북·백엔드·프론트엔드·회귀 테스트는 모두 통과했으나 시각 도해 2종(`unit12-daypilot-fullstack-workflow.svg`, `unit08-mcp-subagent-hitl.svg`)과 보충 코드 메타데이터·집필 계획서 일부 행이 미갱신된 `P1` 결함 3건(`P1-01`, `P1-02`, `P1-03`)을 식별했다.
2. **Round 2 독립 재검증 요약 (`V10-FIX-P1` 반영 후)**: 수리된 4개 파일(`unit12-daypilot-fullstack-workflow.svg`, `unit08-mcp-subagent-hitl.svg`, `web/pre-mid/unit-05/13-streamlit-graph-path-app.html`, `docs/post-mid-textbook-plan.md`)을 정밀 재검증하고 `160`개 HTML · `132`개 노트북 · `24`개 SVG 전수 정적 검사 및 Node `v26.10.0` + `jsdom` DOM·클립보드 시뮬레이션을 재실행한 결과, **3건의 `P1` 결함이 부작용 없이 완전 해소**되었고 신규 결함은 **`0`건**이다. 또한 `notebooks/**`, `src/**`, `apps/**`, `tests/**`, `scripts/**`, `pyproject.toml`, `uv.lock`의 SHA-256 해시는 Round 1과 **100% 동일**하여 실행 코드·앱·테스트 무결성이 그대로 보존되었음을 확인했다.

| 감사 차원 | 점검 범위 (샘플링 없음 · 100% 전수) | Round 2 최종 실측 결과 | 최종 판정 |
|---|---|---|---|
| **Audit 1: 3단계 정본 HITL & 레거시 근절** | `05-07` · `08-13` · `08-16` · `09` · `10B-03` · `11-04` · `12` · `apps/` · `COURSE_NAV` · SVG 24종 | 금지 레거시 심볼 **`0`건**(409파일), `unit12` SVG 내 `HITL` 오표기 **`0`건**(`P1-01` 해소), `unit08` SVG 정본 `HumanInTheLoopMiddleware`·`HITLRequest`·4대 결정 반영 완료(`P1-02` 해소) | **PASS** |
| **Audit 2: 무-DB 문법 우선 탈도메인화** | 문법 우선 노트북·HTML 12종 + `09-02` + 후반부 전체 51개 노트북 | 12종 모두 `post_mid_db`·`init_care_desk_schema`·`psycopg` **`0`건**, `09-02` 비즈니스 테이블 **`0`개**(`PostgresSaver`·`PostgresStore` 영속 6테이블만 생성) | **PASS** |
| **Audit 3: 전수 구조·Raw-Exact·DOM·시수** | `132` 노트북(916셀) · `160` HTML(1,377 코드블록, 1,671 `.code-hl`) · `24` SVG · 시수 · 패키지 | 일반 코드 **594/594** Raw-Exact, 무트림 출력 **593/593** Raw-Exact, 보충 블록 **8/8** `data-source-kind` 완비(`P1-03` 해소), `jsdom` 1,457 그룹·687 복사 오류 **`0`**, 시수 `336+264=600h`(`960h`) 정확 일치 | **PASS** |
| **Audit 4: 자동화 회귀 테스트 4종** | Care 스모크 · 배포 게이트 · DayPilot 백엔드 · DayPilot 프론트 빌드 *(Round 1 실측 + Round 2 실행 코드 SHA-256 100% 불변 확인)* | `6 passed` (`exit 0`) · `DEPLOY_ALLOW` (`exit 0`) · `27 passed` (`exit 0`) · `tsc && vite build` (`exit 0`) + Round 2 실행 대상 전 파일 SHA-256 **100% 동일** | **PASS** |
| **소스 불변성 & 환경 정리** | 보호 대상 `414`파일 (`web/` · `notebooks/` · `src/` · `apps/` · `tests/` · `scripts/` · `pyproject.toml` · `uv.lock`) | Round 2 감사 전후 SHA-256 `7c05dac8...` **100% 일치 (수정 `0`바이트)**, 임시 DB 스키마·외부 스크래치 전량 삭제 | **PASS** |

---

## 1. Round 1 `P1` 결함 3건 수리 재검증 상세 (`P1-01` · `P1-02` · `P1-03` → 전수 해소)

| 결함 ID | 수리 대상 파일 (Round 2 원시 SHA-256) | Round 1 지적 사항 | Round 2 재검증 실측 근거 (라인 · XML · 지오메트리 · 계약) | 재검증 판정 |
|---|---|---|---|---|
| **`P1-01`** | [unit12-daypilot-fullstack-workflow.svg](../../web/assets/images/unit12-daypilot-fullstack-workflow.svg)<br>(`1c5a0ca7...e60754`) | 비-에이전트 CRUD 일괄 정리를 `HITL 승인 모달`·`confirmations (HITL 잠금)`·`schedule_blocks`로 표기 | • XML 파싱 성공 (`1040×580`, `<rect>` 20개 · `<text>` 56개), 신규 라벨 박스 넘침 `0`건<br>• 대소문자 무관 `HITL` 출현 **`0`건**, 구형 `schedule_blocks`·`hitl_confirmations` **`0`건**<br>• `L3`(`<desc>`), `L36`(`④ 일괄 정리 2단계 확인 모달 (BulkConfirm)`), `L47`(`2단계 확인 승인·거절`), `L60`(`2단계 일괄 정리 확인 & SSE 스트리밍`), `L90`(`③ time_blocks (일정 블록)`), `L94`(`④ pending_confirmations (2단계 확인)`), `L134`(`→ 2단계 확인 원자적 DB 반영 실증`) 모두 실물 `BulkConfirmModal.tsx` 및 `db.py` DDL과 **100% 일치** | **RESOLVED (PASS)** |
| **`P1-02`** | [unit08-mcp-subagent-hitl.svg](../../web/assets/images/unit08-mcp-subagent-hitl.svg)<br>(`e1c234f5...dec9bf`) | 구형 단일 문자열 `Command(resume="approve")` 및 Care Desk DB 환불 도메인 문구 노출 | • XML 파싱 성공 (`960×540`, `<rect>` 10개 · `<text>` 37개), 전 텍스트 요소 박스 넘침 **`0`건**<br>• 단순 문자열 `resume="approve"`/`"reject"` **`0`건**, Care Desk DB 환불 문구(`환불 티켓`·`주문 원장`·`DB 상태 변경`) **`0`건**<br>• `L17-18`(`Read · 자동 조회 (False)`, `interrupt_on: False`), `L28-30`(`PIIMiddleware`, `allowed_decisions`, `when`), `L34-38`(`HumanInTheLoopMiddleware(interrupt_on=...)`, `HITLRequest`: `action_requests` · `review_configs`), `L44-45`(`Command(resume={"decisions": [...]})`, 1:1 순서 매핑), `L52-65`(`① approve` · `② edit` · `③ reject` · `④ respond` 4대 결정 카드), `L73`(`SQL·송금은 edit 제외한 정책 권장`) 정본 아키텍처 완벽 반영 | **RESOLVED (PASS)** |
| **`P1-03`** | [13-streamlit-graph-path-app.html](../../web/pre-mid/unit-05/13-streamlit-graph-path-app.html) (`26796725...e776c8`)<br>[post-mid-textbook-plan.md](../../docs/post-mid-textbook-plan.md) (`ce3d6ec1...a519e6d`) | `05-13` 보충 코드 2블록의 `data-source-kind` 누락 및 `post-mid-textbook-plan.md` 세부 표 구제목 잔존 | • `05-13` `L49-50` 및 `L285-286`의 `.code-block-header`와 `<pre>` 모두 `data-code-role="supplement" data-source-file="apps/unit-05/01_langgraph_rag_app.py" data-source-kind="app-excerpt"` 일치 확인 → 전 코퍼스 `8/8` 보충 블록 메타데이터 오류 **`0`건**, `05-13` 일반 코드·출력 Raw-Exact 패리티 100% 유지<br>• `docs/post-mid-textbook-plan.md` `L78`(`[거버넌스 ① HITL] 왜 사람 승인이 필요한가와 HumanInTheLoopMiddleware`), `L81`(`외부 상태 단언(State Assertion) 기초`, 무-DB 인메모리 `OrderLedger`), `L90/92/96/111/123/136-138` 모두 실제 V10 `<h1>` 및 SVG 명세와 동기화 완료; 정규 시수(`264시간` / `600시간` / 총 `960시간`) 불변 확인 | **RESOLVED (PASS)** |

---

## 2. Audit 1 상세 결과: 3단계 정본 HITL 계보 & 프로덕션 확장 전수 검증

### 2.1 금지 레거시 HITL 심볼 전수 스캔 (`docs/reviews/` 제외 활성 텍스트 파일 전수)

`web/`, `notebooks/`, `src/`, `apps/`, `tests/`, `scripts/`, `deploy/`, `.github/`, `README.md`, `docs/*.md` 전수 스캔 결과는 다음과 같다.

| 금지 심볼 | 검출 건수 | 판정 |
|---|---:|---|
| `pending_approvals` | `0` | **PASS** |
| `claim_token` | `0` | **PASS** |
| `lease_expires_at` | `0` | **PASS** |
| `run_agent_simulation` | `0` | **PASS** |
| `HitlApprovalModal` | `0` | **PASS** |

### 2.2 Tier 1 → Tier 2 → Tier 3 & 프로덕션 확장 세부 검증표

| 검증 대상 | 핵심 요구사항 | 실측 근거 (파일 · 라인 · 셀) | 판정 |
|---|---|---|---|
| **Tier 1 (`Unit 05-07`)** | `interrupt_before=["tools"]`, `get_state`(`snapshot.next`), `stream(None, config)` 재개, `get_state_history` 진짜 타임 트래블 재실행, 정적 중단 한계(`Unit 08-13` 진화 동기) | [07-checkpointer-and-threads.html](../../web/pre-mid/unit-05/07-checkpointer-and-threads.html#L306-L433) 및 노트북 `In [5]~[7]`: `paused_snapshot.next == ('tools',)` 확인 → `hitl_graph.stream(None, config_hitl)` 재개(`next == ()`) → `L366-L376`에서 읽기/쓰기 미구분·조건부 정책 불가 한계로 Tier 2(`08-13`) 동기 부여 → `L402`에서 `hitl_graph.stream(None, to_replay.config)`로 체크포인트 `5개 -> 7개` 분기 생성 및 도구 중복 실행 `0회`(`1회` 유지) 실증 | **PASS** |
| **Tier 2 (`Unit 08-13` & `unit08` SVG)** | 무-DB 순수 Python, `create_agent` + `HumanInTheLoopMiddleware` 주축(~85%), `HITLRequest`, 4대 결정(`approve`/`edit`/`reject` 자가교정/`respond`), SQL/금전 `edit` 금지, 병렬 1:1 매핑, `InterruptOnConfig(when=...)`, 저수준 `interrupt()` 3원칙(~15%) | [13-read-write-separation-and-hitl-interrupt.html](../../web/post-mid/unit-08/13-read-write-separation-and-hitl-interrupt.html), [unit08-mcp-subagent-hitl.svg](../../web/assets/images/unit08-mcp-subagent-hitl.svg) 및 노트북 7개 코드 셀(총 `501`줄 중 미들웨어 `459`줄 = **`91.6%`**, 저수준 `interrupt()` `42`줄 = **`8.4%`**): `post_mid_db`/`psycopg` **`0`건**; `In [2]` `HITLRequest`(`action_requests`, `review_configs`); `In [3]` `write_file` 대상 `approve` 및 `edit`(`wrap_tool_call` 자동 노트 단언); `In [4]` `execute_sql`에 `allowed_decisions=["approve", "reject"]`(`edit` 원천 금지) + `reject` 피드백으로 `LIMIT 100` 자가 교정(`270 -> 170건`) + `ask_user` `respond`(`ASK_USER_BODY_RUNS == 0`, `status='success'`); `In [5]` `['send_email', 'schedule_meeting']` 병렬 1:1 `['approve', 'edit']` 및 `InterruptOnConfig(when=amount_krw > 50000)`(`30,000원` 무중단 vs `120,000원` 정지); `In [6]` 저수준 `interrupt()` 3규칙 및 상단 `2회` vs 하단 부작용 `1회` 실증 | **PASS** |
| **Tier 3 백엔드 (`care_agent_api.py` & `static/index.html`)** | `deterministic`·`llm` 동일 `create_agent` + `HumanInTheLoopMiddleware` + `AsyncPostgresSaver` 그래프 공유, `@tool execute_refund_ticket` 내부 트랜잭션(`edit` 금지), 표준 `HITLRequest` & `decisions` 노출 | [care_agent_api.py](../../apps/unit-09/care_agent_api.py#L691-L993): `_build_care_agent`에서 `model`만 전환하며 동일 4종 `@tool`·`HumanInTheLoopMiddleware`(`execute_refund_ticket`: `["approve", "reject"]`, `send_customer_notice`: `["approve", "edit", "reject"]`)·`AsyncPostgresSaver`·`AsyncPostgresStore` 공유; `L821-L960` `@tool execute_refund_ticket` 단일 트랜잭션(`SELECT ... FOR UPDATE` + `uq_active_refund_per_order`); `L1086` 서버단 비허용 `edit` `400` 차단; `L1326` `pg_try_advisory_lock` 동시 재개 `409` 방어; [index.html](../../apps/unit-09/static/index.html#L102-L203) 동적 `allowed_decisions` 렌더링 및 `Object.freeze` + `restoreThreadState` 구현 | **PASS** |
| **평가 확장 (`Unit 08-16` & `Unit 11-04`)** | 가짜 `if/elif` 함수 대신 실제 `create_agent` + `HumanInTheLoopMiddleware` 실행 | [16-agent-trajectory-and-state-assertion-intro.html](../../web/post-mid/unit-08/16-agent-trajectory-and-state-assertion-intro.html#L212-L395): `FakeChatModelWithTools` + 실제 `create_agent` + `HumanInTheLoopMiddleware`로 Case A~D 구동; [04-approval-order-and-db-side-effect-audit.html](../../web/post-mid/unit-11/04-approval-order-and-db-side-effect-audit.html#L173-L341): `DeterministicAuditChatModel(BaseChatModel)` + 실제 `create_agent` + `HumanInTheLoopMiddleware`로 `before`/`paused`/`after` PostgreSQL 스냅샷 및 `uq_active_refund_per_order` `ROLLBACK` 실측 | **PASS** |
| **Tier 3 하네스 (`Unit 10B-03`)** | `create_deep_agent(interrupt_on=...)`의 내부 `HumanInTheLoopMiddleware` 수렴 설명 및 실증 | [03-harness-guardrails-hitl-and-deterministic-testing.html](../../web/post-mid/unit-10b/03-harness-guardrails-hitl-and-deterministic-testing.html#L41-L183) 및 `L401-L510`: `any("HumanInTheLoopMiddleware" in n for n in hitl_harness.nodes) == True` 코드 단언, `edit_file` `reject`/`edit`/`approve` 실증 및 `$0` `InterruptOnConfig(when=...)` 단위 테스트 완비 | **PASS** |
| **`Unit 12` & `apps/daypilot`** | `BulkConfirmModal.tsx` 개명 및 비-에이전트 CRUD `bulk-clear`의 HITL 오표기 제거 | [BulkConfirmModal.tsx](../../apps/daypilot/frontend/src/components/BulkConfirmModal.tsx), [App.tsx](../../apps/daypilot/frontend/src/App.tsx#L5), [test_api_auth_and_concurrency.py](../../apps/daypilot/backend/tests/test_api_auth_and_concurrency.py#L247), [unit12-daypilot-fullstack-workflow.svg](../../web/assets/images/unit12-daypilot-fullstack-workflow.svg) (`HITL` `0`건 · `BulkConfirmModal` / `time_blocks` / `pending_confirmations` 정합), `12강` 개념 구분 박스(`L270-L279`) 전수 일치 | **PASS** |
| **`COURSE_NAV` `"HITL"` 검색** | 사이드바에 `"HITL"` 검색 시 `Unit 08-13` 노출 | [app.js](../../web/assets/js/app.js#L158) `COURSE_NAV` 및 `jsdom` 실제 `#sidebar-search-input` `"HITL"` 입력 시 `08-13`, `09-08`, `10B-03`, `11-04` 총 **4개 핵심 강의** 즉시 노출 및 그룹 자동 펼침 확인 | **PASS** |

---

## 3. Audit 2 상세 결과: DB 필수성 & 문법 우선(Syntax-First) 탈도메인화 검증

지정된 문법·메커니즘 우선 단원 **12개 노트북(`08-03`, `08-03b`, `08-05`, `08-11`, `08-12`, `08-13`, `08-14`, `08-15`, `08-16`, `09-07`, `11-02`, `11-03`)**과 대응 HTML 12편, 그리고 순수 영속 계층 전환 단원 **`09-02`**를 전수 검사한 결과 **100% 통과**했다.

| 단원 ID | 노트북 경로 (`notebooks/`) | `post_mid_db` (코드/전체) | `init_care_desk_schema` (코드/전체) | `psycopg` (코드/전체) | 사용된 경량/영속 메커니즘 | 판정 |
|---|---|---:|---:|---:|---|---|
| `08-03` | `unit-08/03_toolnode_and_create_agent.ipynb` | `0 / 0` | `0 / 0` | `0 / 0` | 순수 Python `@tool` + `ToolNode` vs `create_agent` | **PASS** |
| `08-03b` | `unit-08/03b_agentic_workflows_5stages_with_create_agent.ipynb` | `0 / 0` | `0 / 0` | `0 / 0` | `create_agent` 미들웨어·조합 5단계 워크플로 | **PASS** |
| `08-05` | `unit-08/05_skill_routing_and_token_budget.ipynb` | `0 / 0` | `0 / 0` | `0 / 0` | 로컬 `SKILL.md` 온디맨드 적재 토큰 실측 | **PASS** |
| `08-11` | `unit-08/11_subagent_delegation_and_context_isolation.ipynb` | `0 / 0` | `0 / 0` | `0 / 0` | `InMemorySaver` + 서브에이전트 컨텍스트 격리 | **PASS** |
| `08-12` | `unit-08/12_single_vs_subagent_token_and_trace_audit.ipynb` | `0 / 0` | `0 / 0` | `0 / 0` | `InMemorySaver` + 단일 vs 서브에이전트 토큰 대조 | **PASS** |
| `08-13` | `unit-08/13_read_write_separation_and_hitl_interrupt.ipynb` | `0 / 0` | `0 / 0` | `0 / 0` | `TemporaryDirectory` + 인메모리 리스트 + `InMemorySaver` | **PASS** |
| `08-14` | `unit-08/14_indirect_prompt_injection_and_pii_guardrails.ipynb` | `0 / 0` | `0 / 0` | `0 / 0` | 내장 `PIIMiddleware` + 4계층 가드레일 체이닝 | **PASS** |
| `08-15` | `unit-08/15_gev_verification_and_typesafe_contracts.ipynb` | `0 / 0` | `0 / 0` | `0 / 0` | GEV 자가 검증 그래프 + Pydantic 타입 안전 도구 | **PASS** |
| `08-16` | `unit-08/16_agent_trajectory_and_state_assertion_intro.ipynb` | `0 / 0` | `0 / 0` | `0 / 0` | 인메모리 `OrderLedger` + `FakeChatModelWithTools` + `InMemorySaver` | **PASS** |
| `09-07` | `unit-09/07_fetch_sse_stream_reader_and_error_ui.ipynb` | `0 / 0` | `0 / 0` | `0 / 0` | 순수 SSE 청크 스트림 파서·오류 복구 검증 | **PASS** |
| `11-02` | `unit-11/02_production_rag_temporal_and_citation_eval.ipynb` | `0 / 0` | `0 / 0` | `0 / 0` | 시점·판본 분기 3분리 RAG 채점기 | **PASS** |
| `11-03` | `unit-11/03_agentevals_trajectory_match_modes.ipynb` | `0 / 0` | `0 / 0` | `0 / 0` | `agentevals` 4모드(`strict`·`unordered`·`subset`·`superset`) | **PASS** |
| **`09-02`** | `unit-09/02_postgressaver_and_postgresstore_persistence.ipynb` | URI/연결 헬퍼만 사용 | **`0 / 0` (비즈니스 테이블 0개)** | 스키마 초기화용 | 빈 스키마 `care_u09_02`에 순수 `PostgresSaver`·`PostgresStore` 영속 테이블 **6종**(`checkpoints`, `checkpoint_blobs`, `checkpoint_writes`, `checkpoint_migrations`, `store`, `store_migrations`)만 생성 확인 | **PASS** |

> 참고: 후반부 전체 51개 노트북 중에서도 `Unit 08`에서 `post_mid_db`를 사용하는 노트북은 DB 원장 조회 결합이 본래 학습 목표인 `08-02` **단 1개뿐**이며(`08-01`, `08-03~16` 총 16개 전부 무-DB), `Unit 10B` 3개 노트북 역시 전부 무-DB로 동작한다.

---

## 4. Audit 3 상세 결과: 전수 V8 + V9 구조·Raw-Exact 패리티 & DOM 재검증 (`160` HTML · `132` NB · `24` SVG)

### 4.1 실행 노트북(`132`개) 및 HTML-노트북 패리티 정량 집계 (Round 2 전수 재실행 기준)

| 검증 항목 | 전수 모수 | 통과 / 실측치 | 위반 건수 | 판정 |
|---|---:|---:|---:|---|
| 전체 `.ipynb` 노트북 JSON 로드 및 `.ipynb_checkpoints` 부재 | `132`개 NB | `132 / 132` 로드 성공 (`checkpoints` 폴더 `0`개) | `0` | **PASS** |
| 전체 코드 셀 `ast.parse` / `compile(..., PyCF_ALLOW_TOP_LEVEL_AWAIT)` | `916`개 코드 셀 | `916 / 916` 컴파일 성공 (빈 코드 셀 `0`개) | `0` | **PASS** |
| 전체 코드 셀 실행 완료(`execution_count >= 1`) | `916`개 코드 셀 | `916 / 916` (`execution_count >= 1` 100%) | `0` | **PASS** |
| 미처리 에러 출력(`output_type == "error"`) 및 스트림 `Traceback` | `916`개 코드 셀 | 에러 출력 `0`건 · 미처리 `Traceback` 스트림 `0`건 | `0` | **PASS** |
| 정규 레슨(`132`편) 비-보충(`.code-block-header + pre > code`) **Raw-Exact 코드 일치** | `594`개 블록 | **`594 / 594` (`.strip()` 없이 단일 노트북 셀 `source`와 100% 일치)** *(참고: `01-09:49` 개념 콜아웃 내 무헤더 Traceback 예시 1개 별도 확인)* | `0` | **PASS** |
| 정규 레슨(`132`편) `.nb-output-pre` **무트림(`unstripped`) Raw-Exact 출력 일치** | `593`개 블록 | **`593 / 593` (`html_text == "".join(stream_texts)`, 말미 `\n`까지 100% 일치)** | `0` | **PASS** |
| 전 코퍼스(`160`페이지) `data-code-role="supplement"` 보충 블록 메타데이터 계약 | `8`개 블록 | **`8 / 8` (`header`↔`pre` 속성 100% 일치 · `data-source-kind` `8/8` 유효 · `app-excerpt` 원본 파일 실존 `5/5` · `terminal-command` `3/3`)** | `0` | **PASS** |
| 전역 페이지 매핑 (`HTML` ↔ `COURSE_NAV` ↔ `body[data-page]`) | `160`페이지 | `160 == 160 == 160` (경로 대칭차집합 `0`건; 정규 `132` + 비노트북 `28`) | `0` | **PASS** |
| HTML 태그 스택(`StrictHTMLAuditor`) · 로컬 링크/앵커 · SVG XML 파싱 | `160` HTML + `static/index.html` + `24` SVG | 태그 스택 오류 `0` · 깨진 로컬 `href`/`src`/`#id` `0` · SVG XML 파싱 **`24 / 24`** 성공 | `0` | **PASS** |
| `.code-hl` 강조 스팬 무결성 (`data-tip` 누락 · `<15`자 · 내부 개행 `\n`) | `1,671`개 스팬 | 누락 `0` · `<15`자 `0` (`<20`자도 `0`, 최소 `66`자) · 본문/팁 내부 `\n` `0` · 코드와 동일 문장 `0` | `0` | **PASS** |
| Node `v26.10.0` + `jsdom` 전수 160페이지 팝업(`‹/›`·`Esc`·`✕`) · 탭 · 클립보드 복사 순수성 (Round 2 재실행) | `160`페이지 (`1,377` 코드블록 · `1,457` 그룹 · `687` 복사 버튼) | 초기화 전·후·상호작용 후 문자 변형 `0` · `1,457` 그룹 오픈 및 `506` 다중 그룹 블록 `‹/›` 이동 오류 `0` · `13`개 3탭 동기화 오류 `0` · **`687 / 687` 복사 클릭 시 `data-tip` 혼입 `0`건(원문 100% 일치)** | `0` | **PASS** |
| 커리큘럼 시수 합계 및 `pyproject.toml` / `uv.lock` 무결성 | 전 문서 + 패키지 잠금 | 전반부 `336h`(56+48+88+64+56+24) + 후반부 `264h`(24+104+40+48+8+40) = 정규 **`600h`**, 중간 `80h` + 최종 `248h` + 특강 `32h` = 총 **`960h`** 정확 일치; `pyproject.toml`(38종 의존성) & `uv.lock`(245패키지, `langchain 1.5.2`, `langgraph 1.2.24`, `deepagents 0.7.42`, `agentevals 0.0.9`) 파싱 정상 | `0` | **PASS** |
| 학생 노출 HTML·노트북 내부 QA 마커(`V8`, `V9`, `V10`, `P0`, `P1`, `Raw-Exact`) 유출 | `160` HTML + `132` NB | 내부 QA 마커 유출 **`0`건** *(참고: `04-07` 오케스트레이터 예제의 하위 작업 우선순위 표기 `[T1 · P1]`, `[T2 · P2]`만 존재하며 QA 기호 아님 확인)* | `0` | **PASS** |

### 4.2 보충 코드(`data-code-role="supplement"`) 8개 블록 전수 대조표 (Round 2 재검증 완료)

| HTML 파일 및 줄 번호 | `header` / `pre` 일치 | `data-source-file` | `data-source-kind` | 원본 대조 결과 | 판정 |
|---|---|---|---|---|---|
| [11-streamlit-workflow-inspector.html:245-246](../../web/pre-mid/unit-04/11-streamlit-workflow-inspector.html#L245-L246) | 일치 | `(없음)` | `terminal-command` | `apps/unit-04/01_workflow_inspector.py` 실존 확인 | **PASS** |
| [13-streamlit-graph-path-app.html:49-50](../../web/pre-mid/unit-05/13-streamlit-graph-path-app.html#L49-L50) | 일치 | `apps/unit-05/01_langgraph_rag_app.py` | `app-excerpt` | 원본 파일 실존 · 핵심 발췌 일치 · `data-source-kind="app-excerpt"` 반영 확인 | **PASS** |
| [13-streamlit-graph-path-app.html:285-286](../../web/pre-mid/unit-05/13-streamlit-graph-path-app.html#L285-L286) | 일치 | `apps/unit-05/01_langgraph_rag_app.py` | `app-excerpt` | 원본 파일 실존 · 핵심 발췌 일치 · `data-source-kind="app-excerpt"` 반영 확인 | **PASS** |
| [13-streamlit-graph-path-app.html:487-488](../../web/pre-mid/unit-05/13-streamlit-graph-path-app.html#L487-L488) | 일치 | `(없음)` | `terminal-command` | `apps/unit-05/01_langgraph_rag_app.py` 실존 확인 | **PASS** |
| [04-sse-streaming-and-hitl-resume-endpoints.html:45-46](../../web/post-mid/unit-09/04-sse-streaming-and-hitl-resume-endpoints.html#L45-L46) | 일치 | `apps/unit-09/care_agent_api.py` | `app-excerpt` | 비주석 31/31줄 모두 원본 `care_agent_api.py:962-992`와 정확 일치 | **PASS** |
| [08-hitl-approval-card-and-end-to-end-ui.html:219-220](../../web/post-mid/unit-09/08-hitl-approval-card-and-end-to-end-ui.html#L219-L220) | 일치 | `apps/unit-09/static/index.html` | `app-excerpt` | 비주석 9/9줄 모두 원본 `static/index.html:114-123`과 정확 일치 | **PASS** |
| [08-hitl-approval-card-and-end-to-end-ui.html:231-232](../../web/post-mid/unit-09/08-hitl-approval-card-and-end-to-end-ui.html#L231-L232) | 일치 | `apps/unit-09/static/index.html` | `app-excerpt` | 비주석 4/4줄 모두 원본 `static/index.html:347-350`과 정확 일치 | **PASS** |
| [06-aws-ec2-deploy-reverse-proxy-and-runbook.html:46-47](../../web/post-mid/unit-10/06-aws-ec2-deploy-reverse-proxy-and-runbook.html#L46-L47) | 일치 | `(없음)` | `terminal-command` | `deploy/unit-10/.env.example` 및 `docker-compose.yml` 실존 확인 | **PASS** |

### 4.3 단원별 `.code-hl[data-tip]` 해설 분포표 (`160` HTML · `1,671` 스팬)

| 단원 | HTML 페이지 수 | `.code-hl` 스팬 수 | 최소 `data-tip` 길이(자) | 평균 `data-tip` 길이(자) | 누락 / `<15`자 / 내부 개행 |
|---|---:|---:|---:|---:|---:|
| `guide` | 3 | 2 | 166 | 181.5 | `0 / 0 / 0` |
| `unit-01` | 16 | 132 | 126 | 172.5 | `0 / 0 / 0` |
| `unit-02` | 14 | 103 | 120 | 172.9 | `0 / 0 / 0` |
| `unit-03` | 20 | 156 | 87 | 179.9 | `0 / 0 / 0` |
| `unit-04` | 12 | 89 | 154 | 192.9 | `0 / 0 / 0` |
| `unit-05` | 14 | 110 | 126 | 192.6 | `0 / 0 / 0` |
| `unit-06` | 11 | 117 | 92 | 172.8 | `0 / 0 / 0` |
| `unit-07` | 7 | 75 | 138 | 196.7 | `0 / 0 / 0` |
| `unit-08` | 18 | 296 | 66 | 158.9 | `0 / 0 / 0` |
| `unit-09` | 10 | 99 | 84 | 186.2 | `0 / 0 / 0` |
| `unit-10` | 9 | 102 | 87 | 160.6 | `0 / 0 / 0` |
| `unit-10b` | 4 | 68 | 90 | 186.7 | `0 / 0 / 0` |
| `unit-11` | 9 | 153 | 77 | 142.6 | `0 / 0 / 0` |
| `unit-12` | 13 | 169 | 122 | 168.6 | `0 / 0 / 0` |
| **합계** | **`160`** | **`1,671`** | **최소 `66`자** | — | **`0 / 0 / 0`** |

---

## 5. Audit 4 상세 결과: 4대 자동화 회귀 테스트 스위트 증적 (Round 1 실측 + Round 2 실행 코드 해시 100% 불변 확인)

- **실측 시점 및 범위 구분**: 아래 4대 자동화 회귀 스위트 및 API 타입 계약 검증기는 **Round 1 전수 감사에서 직접 실행하여 전수 Exit Code `0`을 실측**했다. 이어진 `V10-FIX-P1` 수리는 순수 문서·정적 마크업 4개 파일(`SVG` 2종, `05-13.html` 1종, `docs/post-mid-textbook-plan.md` 1종)에만 국한되었으며, Round 2 재검증에서 **`notebooks/**`, `src/**`, `apps/**`, `tests/**`, `scripts/**`, `pyproject.toml`, `uv.lock` 전체 215개 실행·애플리케이션·테스트·잠금 파일의 SHA-256 해시가 Round 1과 1바이트 오차 없이 100% 동일함**(§6.1 표 참조)을 수학적으로 검증했다.

| 번호 | 실행 명령 (Round 1 실측) | 통과 항목 수 / 핵심 출력 | 소요 시간 | 종료 코드 | 판정 |
|---:|---|---|---:|---:|---|
| 1 | `.venv/bin/pytest tests/test_care_service_smoke.py -v` | **`6 passed`** (4대 청정 테이블 · `401/403/404` · `HITLRequest` 재시작 복원 · `edit` `400` 차단 · 동시 승인 `[200, 409]` · `reject` 무변경 · 다중 인스턴스 `pg_try_advisory_lock` · 게이트 PII 변이 차단) | `16.60s` | `0` | **PASS** |
| 2 | `.venv/bin/python scripts/run_deploy_gate.py` | **`"decision": "DEPLOY_ALLOW"`** (`checked_cases: 2`, `p95_latency_sec: 0.1026`, `avg_cost_per_1k_usd: 0.1657`, `reasons: []`) | `< 1.0s` | `0` | **PASS** |
| 3 | `PYTHONPATH=apps/daypilot/backend/src .venv/bin/pytest apps/daypilot/backend/tests -v` | **`27 passed`** (3대 에이전트 가드/훅 · FastMCP 인스펙터 · `401/403/404` 멀티테넌트 격리 · `bulk_confirm` 6중 동시 `[200, 409×5]` 원자성 · SSE 브리핑 · 도메인 경계값 TDD) | `2.01s` | `0` | **PASS** |
| 4 | `cd apps/daypilot/frontend && npm run build` | **`tsc --noEmit && vite build` 성공** (`35 modules transformed`, `BulkConfirmModal.tsx` 포함 정적 타입·프로덕션 번들 빌드 성공) | `0.36s` | `0` | **PASS** |
| (보조) | `.venv/bin/python apps/daypilot/scripts/check_api_types.py` | `[OK] API contract check passed: 3 enums & 14 models 100% synchronized.` | `< 0.2s` | `0` | **PASS** |

<details>
<summary>Round 1 회귀 테스트 1~4 실제 실행 원문 로그 펼치기</summary>

```text
$ .venv/bin/pytest tests/test_care_service_smoke.py -v --color=no
collected 6 items
tests/test_care_service_smoke.py::test_init_care_desk_schema_clean_business_tables PASSED [ 16%]
tests/test_care_service_smoke.py::test_auth_readonly_streaming_and_prompt_injection_defense PASSED [ 33%]
tests/test_care_service_smoke.py::test_hitl_pause_restart_persistence_and_concurrent_approve PASSED [ 50%]
tests/test_care_service_smoke.py::test_hitl_reject_keeps_order_delivered_and_notice_edit_supported PASSED [ 66%]
tests/test_care_service_smoke.py::test_multi_instance_advisory_lock_exclusivity PASSED [ 83%]
tests/test_care_service_smoke.py::test_pii_masking_and_indirect_injection_sanitizer PASSED [100%]
============================== 6 passed in 16.60s ==============================
EXIT_1=0

$ .venv/bin/python scripts/run_deploy_gate.py
{
  "decision": "DEPLOY_ALLOW",
  "exit_code": 0,
  "checked_cases": 2,
  "p95_latency_sec": 0.1026,
  "avg_cost_per_1k_usd": 0.1657,
  "cost_metric_note": "tiktoken 실측 입출력 토큰 기반 시나리오 단가 추정치",
  "reasons": [],
  "commit_sha": "local-dev",
  "schema": "care_ci_gate_cli"
}
EXIT_2=0

$ PYTHONPATH=apps/daypilot/backend/src .venv/bin/pytest apps/daypilot/backend/tests -v --color=no
collected 27 items
... (27/27 PASSED) ...
============================== 27 passed in 2.01s ==============================
EXIT_3=0

$ (cd apps/daypilot/frontend && npm run build)
> daypilot-frontend@0.1.0 build
> tsc --noEmit && vite build
vite v6.4.6 building for production...
✓ 35 modules transformed.
dist/index.html                   0.51 kB │ gzip:  0.38 kB
dist/assets/index-BpxBV9I7.css   14.64 kB │ gzip:  3.44 kB
dist/assets/index-Dn8ht5RU.js   246.24 kB │ gzip: 76.19 kB
✓ built in 363ms
EXIT_4=0
```

</details>

---

## 6. SHA-256 소스 무변경 증명 (Immutability Proof) & 임시 자원 정리

Round 2 재검증 착수 직전과 본 보고서 작성 직후에 `web/**`, `notebooks/**`, `src/**`, `apps/**`(`node_modules`/`dist` 제외), `tests/**`, `scripts/**`, `pyproject.toml`, `uv.lock` 전체 **414개 보호 소스 파일**(및 본 보고서를 제외한 저장소 전체 **1,328개 비캐시 파일**)의 SHA-256 해시를 전수 산출·대조한 결과 **Round 2 감사 중 추가 `0`건 · 삭제 `0`건 · 바이트 변경 `0`건**임을 증명하며, 동시에 실행 코드 영역이 Round 1과 **100% 동일**함을 함께 기록한다.

### 6.1 Round 1 대비 수리 범위 및 Round 2 감사 전후 집계 SHA-256 (`json.dumps(path_to_sha256, sort_keys=True)` 기준)

| 검증 대상 범위 | 파일 수 | Round 1 SHA-256 | Round 2 재검증 전 SHA-256 | Round 2 재검증 후 SHA-256 | Round 1 대비 / Round 2 불변성 |
|---|---:|---|---|---|---|
| **전체 보호 대상 (`414`개 소스 통합 매니페스트)** | `414` | `d313aa4a4dc25b80a7978dc4453774dc44ca242226d0f3d0dab97d606cc6e057` | `7c05dac8d1cf4a9aab1b715baa0c1536425f5cd0dc6d189a89c56f15332a4725` | `7c05dac8d1cf4a9aab1b715baa0c1536425f5cd0dc6d189a89c56f15332a4725` | `web/` 3파일 수리 반영 · **R2 전후 100% 동일** |
| **저장소 전체 비캐시 파일 (본 보고서 제외)** | `1,328` | `5c8940834941893c73a9b244cf3c37aeb97775f67a2fc92b4ed6015005230b29` | `480b2c72f6465c058d54e141e87f1e24485d738b2424163c84a90f8881dda6c6` | `480b2c72f6465c058d54e141e87f1e24485d738b2424163c84a90f8881dda6c6` | `V10-FIX-P1` 4파일만 변경 · **R2 전후 100% 동일** |
| `web/**` (160 HTML + CSS/JS/SVG/이미지) | `199` | `926b4350e1f52b6195c46088dc748939a5c3b573d5f6504c931bc7ba7a03b1ef` | `5d00bee291b4afb32c8c99bcba966f93f761c9d8656ad3a2e8f0f47ca10d84c3` | `5d00bee291b4afb32c8c99bcba966f93f761c9d8656ad3a2e8f0f47ca10d84c3` | `P1-01/02/03` 3파일 수리 · **R2 전후 100% 동일** |
| `notebooks/**` (132 `.ipynb` 전체) | `132` | `aa6cca8a494693925fd9fc59d6c3d6d82adc649f65f71b4b65d82abdc33214b2` | `aa6cca8a494693925fd9fc59d6c3d6d82adc649f65f71b4b65d82abdc33214b2` | `aa6cca8a494693925fd9fc59d6c3d6d82adc649f65f71b4b65d82abdc33214b2` | **Round 1 · R2 전 · R2 후 100% 동일** |
| `src/**` | `4` | `d5da0c237dcb18ad769681a0af186d2de0951e43a324b750c49c4a8cdd2272ab` | `d5da0c237dcb18ad769681a0af186d2de0951e43a324b750c49c4a8cdd2272ab` | `d5da0c237dcb18ad769681a0af186d2de0951e43a324b750c49c4a8cdd2272ab` | **Round 1 · R2 전 · R2 후 100% 동일** |
| `apps/**` (10개 실행 앱 소스 전체) | `74` | `70b358e930c555b6b45b20c424759736f29a3e23f3f963b99327fa31a4fef9f5` | `70b358e930c555b6b45b20c424759736f29a3e23f3f963b99327fa31a4fef9f5` | `70b358e930c555b6b45b20c424759736f29a3e23f3f963b99327fa31a4fef9f5` | **Round 1 · R2 전 · R2 후 100% 동일** |
| `tests/**` | `1` | `8de608a2dd028f74e338110bf4cff4bb46797aa65cbd9bc6f74853fce1c9969e` | `8de608a2dd028f74e338110bf4cff4bb46797aa65cbd9bc6f74853fce1c9969e` | `8de608a2dd028f74e338110bf4cff4bb46797aa65cbd9bc6f74853fce1c9969e` | **Round 1 · R2 전 · R2 후 100% 동일** |
| `scripts/**` | `2` | `5b305c8fa5dd4a8356c30a2c412903239d1d829e6fc4a5dbbf8700d9c9d0055a` | `5b305c8fa5dd4a8356c30a2c412903239d1d829e6fc4a5dbbf8700d9c9d0055a` | `5b305c8fa5dd4a8356c30a2c412903239d1d829e6fc4a5dbbf8700d9c9d0055a` | **Round 1 · R2 전 · R2 후 100% 동일** |
| `pyproject.toml` (단일 파일 원시 SHA-256) | `1` | `71ec85a4d084a4d565588315ea9879f22b77ceb15dc2010050f822aef3f0647e` | `71ec85a4d084a4d565588315ea9879f22b77ceb15dc2010050f822aef3f0647e` | `71ec85a4d084a4d565588315ea9879f22b77ceb15dc2010050f822aef3f0647e` | **Round 1 · R2 전 · R2 후 100% 동일** |
| `uv.lock` (단일 파일 원시 SHA-256) | `1` | `6fe47fb56fb841c59fd4f4f43df46a4c81e4aeec69d9c07a1939de8816b67982` | `6fe47fb56fb841c59fd4f4f43df46a4c81e4aeec69d9c07a1939de8816b67982` | `6fe47fb56fb841c59fd4f4f43df46a4c81e4aeec69d9c07a1939de8816b67982` | **Round 1 · R2 전 · R2 후 100% 동일** |

### 6.2 핵심 V10 대상 및 `V10-FIX-P1` 수리 파일 원시 SHA-256

| 파일 경로 | 원시 파일 SHA-256 (Round 2 감사 전·후 동일) | 비고 |
|---|---|---|
| `web/assets/images/unit12-daypilot-fullstack-workflow.svg` | `1c5a0ca7c54d5b16651dd50593d476c07adc9a1e87bef1a340d6cfde21e60754` | `V10-FIX-P1` (`P1-01` 해소) |
| `web/assets/images/unit08-mcp-subagent-hitl.svg` | `e1c234f5adefde9268595332508069eed534ee986e07ccffaedea854c9dec9bf` | `V10-FIX-P1` (`P1-02` 해소) |
| `web/pre-mid/unit-05/13-streamlit-graph-path-app.html` | `26796725589304bc69645e7cf81e3f7be6a11579c518c5fc2f2d3544b2e776c8` | `V10-FIX-P1` (`P1-03` 해소) |
| `docs/post-mid-textbook-plan.md` | `ce3d6ec13cd18f60f8b14617554954425841eb53c7462d53dbd484431a519e6d` | `V10-FIX-P1` (`P1-03` 해소) |
| `web/pre-mid/unit-05/07-checkpointer-and-threads.html` | `bb3150d3b45ebe57f3691a095d9cb50abde8ac63e110cf632d4567dd98f77d88` | Round 1과 동일 |
| `notebooks/unit-05/07_checkpointer_and_threads.ipynb` | `492efc81cb6163bdd77ad5361038c8a924e908190c5ba8d902065b5eaf1d9aaa` | Round 1과 동일 |
| `web/post-mid/unit-08/13-read-write-separation-and-hitl-interrupt.html` | `1c388f03b57b29d62ec397d9cc3c752a95e94918a9c906f8da7244a8e54cdd5c` | Round 1과 동일 |
| `notebooks/unit-08/13_read_write_separation_and_hitl_interrupt.ipynb` | `a8918605ced6c4cd0048a6cca5aae63affd12b714a6a9dd4bba21b1c84205a96` | Round 1과 동일 |
| `web/post-mid/unit-08/16-agent-trajectory-and-state-assertion-intro.html` | `7655c9c7f2af7e35a1d89556b4e8c52656533c42c15780a735ae93cc074acd63` | Round 1과 동일 |
| `notebooks/unit-08/16_agent_trajectory_and_state_assertion_intro.ipynb` | `ca622f1e1df035b43616481de7a7fa2225fc45f0103b6d5b24088b7487428029` | Round 1과 동일 |
| `web/post-mid/unit-09/02-postgressaver-and-postgresstore-persistence.html` | `d7dd1c3c5b26cfff1a5282b95c7c8d4b54f6a366973329a61105cd6d046b421d` | Round 1과 동일 |
| `notebooks/unit-09/02_postgressaver_and_postgresstore_persistence.ipynb` | `c544d9d8b338eaddf49e7a2085b40e16fa3b0e7ca21aa3fb06ab663949b2ed14` | Round 1과 동일 |
| `web/post-mid/unit-10b/03-harness-guardrails-hitl-and-deterministic-testing.html` | `be89dcd9afbf16d2e76604880e31225e08c8c1299e802da453026b79eb2a8599` | Round 1과 동일 |
| `notebooks/unit-10b/03_harness_guardrails_hitl_and_deterministic_testing.ipynb` | `b390b03080a64ad1107d0e29d85d8ac7311e4e8a030cc7dbaf69bf738a54bd46` | Round 1과 동일 |
| `web/post-mid/unit-11/04-approval-order-and-db-side-effect-audit.html` | `ab8f5e000fa664bb01fef269a35d354caaa75649db25aa4a1d85e14884a8d3de` | Round 1과 동일 |
| `notebooks/unit-11/04_approval_order_and_db_side_effect_audit.ipynb` | `e011b33a3303a299b2b305ee580c8a36388dffbbef261fc827931be0a32f3bbc` | Round 1과 동일 |
| `apps/unit-09/care_agent_api.py` | `af09b6e32941bc7b203971869147ce71ff28a09d892d33fd6e1d1ad625f1b865` | Round 1과 동일 |
| `apps/unit-09/static/index.html` | `00de088c44d1a7163c23c6cadd59dbcff5cdaac7b09997eadf33ff44c0def9ec` | Round 1과 동일 |
| `apps/daypilot/frontend/src/components/BulkConfirmModal.tsx` | `dc1d6d1fa74518400bb73fb2d23d6d6b45fe1ce2677509e6729bd0670a052530` | Round 1과 동일 |
| `tests/test_care_service_smoke.py` | `e0242127a804680ca854caffeab4aa22933f9075b7a3ec841e468ee83df29726` | Round 1과 동일 |
| `scripts/run_deploy_gate.py` | `429055db48fc77e4666a7849ea90f6b8b350a390c09c7466f21dcaa941352b4e` | Round 1과 동일 |
| `web/assets/js/app.js` | `f5d16369b4f9c63c88f9ccbbdb42feee6a057bfc06e1468d0cca6e878ae2cc3f` | Round 1과 동일 |

### 6.3 PostgreSQL 테스트 스키마 및 임시 감사 스크립트 정리 확인

1. **PostgreSQL 임시 회귀 테스트 스키마 정리**: Round 1 회귀 테스트가 생성·사용한 임시 스키마 12개(`care_ci_gate_cli`, `daypilot_test`, `care_u10_schema_clean`, `care_u10_readonly_sec`, `care_u10_hitl_approve`, `care_u10_hitl_reject_edit`, `care_u10_multi_inst`, `care_u10_pytest_frag_token_0`, `care_u10_pytest_obj_num_key_split_1`, `care_u10_pytest_intr_token_leak_2`, `care_u10_pytest_intr_field_leak_3`, `care_u10_pytest_benign_num_keys_0`)를 `DROP SCHEMA IF EXISTS ... CASCADE`로 제거 완료했으며, Round 2에서는 DB를 일절 변경하지 않았다.
2. **임시 감사 스크립트·아티팩트 삭제**: 저장소 외부 스크래치 폴더에 작성했던 Round 2 정적·`jsdom` 재검증 스크립트 및 해시 매니페스트 JSON을 전량 삭제하고, 저장소 내 감사 산출물이 본 보고서(`docs/reviews/v10-hitl-and-pedagogy-qa-review.md`) 단 1개뿐임을 최종 검증했다.
