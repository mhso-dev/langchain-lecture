# SPEC-001 구현 설계서 (plan.md)

## 1. 아키텍처 개요 및 계층 경계

`AGENTS.md`의 단방향 아키텍처와 **단일 파일 300줄 미만** 제약을 준수하여 백엔드 5계층과 프론트엔드 3계층으로 분리 설계합니다.

- **백엔드 (`backend/src/daypilot/`)**:
  1. `schemas/models.py`: Pydantic v2 요청·응답 모델 및 `TaskStatus`, `TaskPriority`, `ConfirmationStatus` Enum
  2. `domain/scheduler.py`: `detect_time_conflicts`, `validate_subtask_deadlines`, `requires_bulk_confirmation` 순수 함수
  3. `infra/db.py` & `infra/repository.py`: `AsyncConnectionPool` 관리, 스키마(`DAYPILOT_DB_SCHEMA`) DDL 초기화, 멀티테넌트 및 원자적 일괄 정리 확인 쿼리
  4. `agents/planner_agent.py`: LangChain v1 `create_agent` + `@tool` 기반 듀얼 모드(`deterministic` / `llm`) 플래너·브리핑 에이전트
  5. `api/app.py`: FastAPI 엔드포인트, `X-User-Id` 헤더 검증, 도메인 예외(`PermissionError` -> `403`, 경합 -> `409`) 매핑, SSE 응답
- **프론트엔드 (`frontend/src/`)**:
  1. `types/api.ts`: 백엔드 스키마와 필드명 1:1로 동기화되는 TypeScript 타입 정의 (`scripts/check_api_types.py`로 검사)
  2. `api/client.ts`: REST 호출 및 `fetch` `ReadableStream` 기반 SSE 청크 파서
  3. `components/`: `GoalDecomposerCard`, `KanbanBoard`, `TimeBlockConflictPanel`, `DailyBriefingDrawer`, `BulkConfirmModal` + `App.tsx`

---

## 2. PostgreSQL 데이터 모델 (4종 핵심 테이블)

모든 테이블은 `${DAYPILOT_DB_SCHEMA}` 스키마 내부에 격리 생성되어 타 프로젝트 스키마와 충돌하지 않습니다.

| 테이블명 | 주요 컬럼 | 제약 조건 및 인덱스 |
| :--- | :--- | :--- |
| `goals` | `id (UUID PK)`, `user_id (TEXT)`, `goal_title (TEXT)`, `target_date (DATE)`, `daily_focus_hours ( NUMERIC )`, `created_at (TIMESTAMPTZ)` | `user_id` 인덱스 |
| `tasks` | `id (UUID PK)`, `user_id (TEXT)`, `goal_id (UUID NULL FK)`, `title (TEXT)`, `status (TEXT)`, `priority (TEXT)`, `estimated_minutes (INT)`, `due_date (DATE NULL)`, `created_at (TIMESTAMPTZ)` | `status IN ('TODO','IN_PROGRESS','DONE')`, `(user_id, status)` 인덱스 |
| `time_blocks` | `id (UUID PK)`, `user_id (TEXT)`, `task_id (UUID NULL FK)`, `title (TEXT)`, `start_at (TIMESTAMPTZ)`, `end_at (TIMESTAMPTZ)`, `created_at (TIMESTAMPTZ)` | `CHECK (end_at > start_at)`, `(user_id, start_at)` 인덱스 |
| `pending_confirmations` | `id (UUID PK)`, `user_id (TEXT)`, `action_type (TEXT)`, `target_task_ids (JSONB)`, `reason (TEXT)`, `status (TEXT)`, `created_at (TIMESTAMPTZ)`, `resolved_at (TIMESTAMPTZ NULL)` | `status IN ('PENDING','APPROVED','REJECTED')` |

---

## 3. REST & SSE API 엔드포인트 명세

모든 비즈니스 엔드포인트(`/api/health` 제외)는 `X-User-Id` 헤더를 필수로 요구합니다.

| 메서드 | 경로 | 요청 바디 | 응답 모델 / 포맷 | 핵심 동작 및 상태 코드 |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/api/health` | - | `{"status": "ok", ...}` | 서버·스키마·에이전트 모드 상태 점검 (`200`) |
| `POST` | `/api/goals/decompose` | `GoalDecomposeRequest` | `GoalDecomposeResponse` | 에이전트 목표 분해 후 `Goal` + 하위 `Task` 일괄 저장 (`200`) |
| `GET` | `/api/tasks` | - | `list[TaskRead]` | 현재 `X-User-Id` 소유 할 일 목록 조회 (`200`) |
| `POST` | `/api/tasks` | `TaskCreate` | `TaskRead` | 단일 할 일 직접 생성 (`201`) |
| `PATCH` | `/api/tasks/{task_id}/status` | `TaskStatusUpdate` | `TaskRead` | 할 일 상태 변경 (`200`, 타인 소유 `403`, 미존재 `404`) |
| `POST` | `/api/tasks/bulk-clear` | `BulkClearRequest` | `BulkClearResponse` | 완료 정리 또는 미완료 `<3` 즉시 삭제 / 미완료 `>=3` 2단계 확인 `PENDING` 생성 (`200`) |
| `POST` | `/api/confirmations/{confirmation_id}/resolve` | `ConfirmationResolveRequest` | `ConfirmationRead` | 원자적 승인(+대상 할 일 삭제) 또는 거절 (`200`, 타인 `403`, 중복/경합 `409`) |
| `GET` | `/api/time-blocks` | - | `list[TimeBlockRead]` | 현재 사용자 일정 블록 목록 조회 (`200`) |
| `POST` | `/api/time-blocks` | `TimeBlockCreate` | `TimeBlockCheckResponse` | 일정 블록 저장 및 기존 일정과의 `conflicts` 목록 동시 반환 (`201`) |
| `POST` | `/api/agent/briefing/stream` | `BriefingRequest` | `text/event-stream` | `token`, `summary`, `done` SSE 이벤트 실시간 스트리밍 (`200`) |
