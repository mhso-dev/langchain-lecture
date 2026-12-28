# DayPilot 에이전트 엔지니어링 헌법 (AGENTS.md — SSOT)

`DayPilot`은 상위 목표(`Goal`)를 실행 가능한 세부 할 일(`Task`)로 자동 분해하고, 일정 블록(`TimeBlock`)의 시간 충돌을 탐지하며, 3열 칸반 보드·파괴적 일괄 정리 2단계 확인(Bulk Confirmation)·실시간 SSE 데일리 브리핑을 제공하는 AI 스마트 일정·할 일 비서 웹 애플리케이션입니다. 본 문서는 프로젝트의 공통 기준이 되는 정본(Single Source of Truth, SSOT)으로서 모든 코딩 에이전트와 개발자가 예외 없이 준수해야 할 아키텍처·도메인·보안·검증 규칙을 정의합니다.

---

## 1. 실행·검증 명령 표준 & 기술 스택

코드를 생성하거나 수정한 직후에는 반드시 아래 3단계 표준 검증 명령을 실행해 `exit 0` 통과를 확인해야 합니다.

- **백엔드 테스트**:
  ```bash
  PYTHONPATH=backend/src uv run pytest backend/tests -q
  ```
- **API 계약 동기화 검사 (FastAPI Pydantic ↔ React TypeScript)**:
  ```bash
  python3 scripts/check_api_types.py
  ```
- **프론트엔드 타입 체크**:
  ```bash
  cd frontend && npx tsc --noEmit
  ```

- **기술 스택**: 백엔드는 Python 3.12(`uv`) · FastAPI(async) · PostgreSQL(`psycopg_pool.AsyncConnectionPool`) · LangChain v1(`langchain.agents.create_agent`), 프론트엔드는 React 19 · Vite · TypeScript(`strict: true`) · Tailwind CSS입니다. 폐기된 LangChain v0 API(`LLMChain`, `initialize_agent`, `langgraph.prebuilt.create_react_agent`)는 사용하지 않습니다.

로컬 개발 시 PostgreSQL 스키마는 `DAYPILOT_DB_SCHEMA`(기본값 `daypilot_dev`, 자동화 테스트 시 `daypilot_test`)로 격리합니다. 목표 분해와 데일리 브리핑은 기본 설정(`DAYPILOT_AGENT_MODE=llm`)에서 `gpt-6-luna`를 호출합니다. 저장소 루트의 `.env`에 `OPENAI_API_KEY`를 설정하세요.

---

## 2. 최소 유료 요금제 기준 권장 모델 · Effort 운영 표준

실무 비용 효율과 추론 품질을 동시에 달성하기 위해 작업 난이도별로 아래 모델·Effort 조합을 표준으로 운영합니다.

| 코딩 에이전트 | 기준 요금제 | 일상 구현 · UI · 보일러플레이트 | 아키텍처 설계 · 동시성 트랜잭션 · 보안 감사 |
| :--- | :--- | :--- | :--- |
| **Claude Code** | `Claude Pro` ($20/월) | `sonnet` + `medium` | `opus` + `high` |
| **OpenAI Codex** | `ChatGPT Plus` ($20/월) | 주력 코딩 모델(`gpt-6-astra` 등) + `medium` | `gpt-6-astra` + `high` (`model_reasoning_effort = "high"`) |
| **Google Antigravity** | `Google AI Pro` ($19.99/월) | `Gemini 4 Hydrogen` / `Carbon` (`medium` / `high`) | `Gemini 4 Neon (High)` 또는 `Orchestrator (Neon)` |

- 명세 수립(`SDD`), DB 동시성 잠금(`409 Conflict`), 멀티테넌트 인가(`403 Forbidden`), 최종 QA 감사는 반드시 상위 추론 모드(`high`) 또는 전용 감사 서브에이전트(`qa-security-auditor` — 파일 편집 도구 미부여, Codex는 읽기 전용 샌드박스)에 위임합니다.

---

## 3. DDD 보편 언어 사전 (Glossary)

코드베이스·DB 스키마·REST/SSE API·프론트엔드 UI 전반에서 아래 보편 언어(Ubiquitous Language) 외의 동의어(`todo_state`, `item`, `schedule_slot` 등) 혼용을 금지합니다.

- **`Goal` (상위 목표)**: 사용자가 달성하고자 하는 중·단기 목표 단위. 목표 제목(`goal_title`), 목표 마감일(`target_date`), 일일 집중 가능 시간(`daily_focus_hours`)을 가집니다.
- **`Task` (실행 가능한 세부 할 일)**: `Goal`로부터 분해되거나 사용자가 직접 등록한 최소 실행 단위. 소요 예상 분(`estimated_minutes`), 우선순위, 상태, 마감일을 포함합니다.
- **`TimeBlock` (일정 블록)**: 특정 날짜·시각 구간(`start_at` ~ `end_at`)이 지정된 집중 작업 또는 미팅 블록입니다.
- **`TaskStatus` (할 일 상태)**: 오직 `TODO | IN_PROGRESS | DONE` 3가지 리터럴만 허용합니다.
- **`TaskPriority` (할 일 우선순위)**: 오직 `LOW | MEDIUM | HIGH` 3가지 리터럴만 허용합니다.
- **`ConfirmationStatus` (일괄 정리 확인 상태)**: 파괴적 작업(미완료 다건 삭제 등)의 2단계 확인 수명 주기를 나타내며 `PENDING | APPROVED | REJECTED` 3가지 리터럴만 허용합니다.

---

## 4. 디렉터리 · 모듈 단방향 경계 (단일 파일 300줄 미만)

컨텍스트 오염과 스파게티 결합을 방지하기 위해 **모든 백엔드(`backend/src`) 및 프론트엔드(`frontend/src`) 소스 파일은 반드시 단일 파일 300줄 미만**으로 유지합니다.

### 백엔드 5계층 단방향 의존 규칙
```text
schemas -> domain -> infra -> agents -> api
```
화살표 읽는 법: `A -> B`는 **B가 A를 임포트할 수 있다**(데이터·의존이 왼쪽에서 오른쪽으로 흐른다)는 뜻입니다. 왼쪽 계층은 자기보다 오른쪽에 있는 계층을 절대 임포트하지 않습니다.
1. `schemas` (`daypilot/schemas/models.py`): 순수 Pydantic 입출력 계약 및 Enum 정의. 가장 왼쪽 계층이므로 다른 DayPilot 계층을 참조하지 않으며 DB나 HTTP 프레임워크도 임포트하지 않습니다.
2. `domain` (`daypilot/domain/scheduler.py`): 외부 I/O가 전혀 없는 순수 비즈니스 규칙(시간 충돌 판정, 마감일 검증, 일괄 정리 2단계 확인 임계값 계산).
3. `infra` (`daypilot/infra/db.py`, `repository.py`): `psycopg_pool.AsyncConnectionPool` 기반 PostgreSQL 영속성 및 원자적 상태 전이 쿼리.
4. `agents` (`daypilot/agents/planner_agent.py`): LangChain v1 `create_agent` 및 `@tool` 기반 목표 분해·데일리 브리핑 스트리밍 에이전트.
5. `api` (`daypilot/api/app.py`): FastAPI 라우터, `X-User-Id` 테넌트 인증/인가 매핑, SSE 스트리밍 응답 조립.

### 프론트엔드 3계층 단방향 의존 규칙
```text
types -> api -> components
```
1. `types` (`src/types/api.ts`): 백엔드 JSON 계약(`snake_case`)과 1:1 대응하는 TypeScript 인터페이스 및 유니온 타입.
2. `api` (`src/api/client.ts`, `src/api/guards.ts`): `X-User-Id` 헤더 주입 REST 호출기, 응답 JSON 런타임 타입 가드, `ReadableStream` 기반 SSE 이벤트 파서.
3. `components` (`src/components/*.tsx`, `App.tsx`): 상태 표시 및 사용자 상호작용 UI 컴포넌트.

---

## 5. 도메인·보안 절대 불변식 & 금지 규칙

1. **타임존 인지 시각 및 구간 유효성**:
   - 모든 날짜·시각(`start_at`, `end_at`, `created_at` 등)은 타임존이 명시된 ISO-8601(`Asia/Seoul`, `+09:00` KST 기준) `datetime`으로 처리합니다.
   - 모든 `TimeBlock`은 반드시 `end_at > start_at`을 만족해야 하며, 끝점만 맞닿은 구간(`candidate_start == existing_end` 또는 `candidate_end == existing_start`)은 충돌로 판정하지 않습니다.
2. **멀티테넌트 격리 (`401` / `403`)**:
   - 모든 비즈니스 API 요청은 `X-User-Id` 헤더를 필수로 요구하며, 누락 또는 공백일 경우 `401 Unauthorized`를 반환합니다.
   - 모든 영속 엔티티는 `user_id`를 기록하며, 타 사용자의 `Task` 상태 변경이나 `Confirmation` 결재를 시도하면 즉시 `403 Forbidden`을 반환합니다.
3. **파괴적 일괄 정리 2단계 확인 임계값 및 동시성 원자성 (`409 Conflict`)**:
   - `bulk-clear`에서 `include_unfinished=true`이고 현재 사용자의 미완료(`TODO` 또는 `IN_PROGRESS`) 할 일이 **3건 이상**일 때, 즉시 삭제하지 않고 반드시 `PENDING` 상태의 확인 요청(`Confirmation`)을 생성해 사용자의 2단계 재확인 후 실행합니다.
   - 승인 결재(`resolve`)는 DB 조건부 원자적 갱신(`WHERE id = %s AND user_id = %s AND status = 'PENDING'`)으로 처리하여, 동일 승인 건의 중복·동시 요청 시 최초 1건만 `200 OK`를 반환하고 나머지는 모두 `409 Conflict`를 보장합니다.
4. **에이전트 가드레일 및 금지 규칙**:
   - `.env`, `.pem`, `.key`, `secrets.*` 등 비밀정보 파일 열람·출력 및 셸 유출(`cat .env` 등)을 절대 금지합니다.
   - 사전 승인되지 않은 임의 외부 패키지 설치 및 파괴적 명령(`git push --force`, `DROP SCHEMA`, `TRUNCATE TABLE`, `rm -rf /`)을 금지합니다.
   - TDD `GREEN` 구현 단계(`DAYPILOT_LOCK_TESTS=1`)에서는 `tests/` 디렉터리나 `test_*.py` 테스트 코드를 임의로 수정·삭제해 테스트를 통과시키는 행위를 엄격히 금지합니다.
5. **프론트엔드 타입 안전 경계 (`any` · 비검증 `as` 금지)**:
   - `any`와 비검증 타입 단언(`as T`, `as unknown as T`)을 쓰지 않습니다(`as const`만 허용). `tsconfig.json`의 `strict: true`는 암시적 `any`만 막을 뿐 명시적 `any`·`as` 단언은 통과시키므로, 이 규칙은 리뷰와 테스트(`test_f06_frontend_isolation_guards_and_source_line_cap`)로 점검합니다.
   - HTTP 응답·SSE 이벤트처럼 프로그램 밖에서 들어온 JSON은 `unknown`으로 받아 `src/api/guards.ts`의 런타임 타입 가드를 통과한 뒤에만 `src/types/api.ts` 타입으로 사용합니다. 가드 실패는 `ApiContractError`로 드러냅니다.

---

## 6. Code Review Rules

PR 생성 및 완료 보고 전 `qa-security-auditor` 또는 작성자는 아래 항목을 전수 점검합니다.

1. **계약 일치성**: `scripts/check_api_types.py`가 `0`으로 통과하며, JSON 직렬화 필드명이 백엔드·프론트엔드 모두 `snake_case`로 일치하는가? 응답 타입을 추가·변경했다면 `src/api/guards.ts`의 가드도 함께 갱신했는가?
2. **권한 우회 차단**: 모든 변경/삭제 쿼리가 소유자 검증 후 실행되며, 교차 테넌트 접근 시 `404` 은닉이나 `200` 오동작 없이 명확히 `403 Forbidden`을 반환하는가?
3. **경합 안전성**: `Confirmation` 승인 시 할 일 삭제와 상태 갱신이 단일 트랜잭션 내부에서 원자적으로 처리되는가?
4. **경계값 테스트**: 일정 블록 끝점 접촉, 마감일 초과 하위 할 일, 미완료 `2건` vs `3건` 임계값이 자동화 테스트로 검증되었는가?
5. **모듈 위생**: 모든 소스 파일이 300줄 미만이며 역방향 계층 임포트(`domain`이 `infra`나 `api`를 참조하는 등)가 없는가?
