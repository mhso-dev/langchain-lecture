# SPEC-001 원자적 태스크 체크리스트 (tasks.md)

각 슬라이스는 계층을 아래에서 위로 한 단계씩 쌓는 **계층별 단계적 구축(Layered Slice)** 단위이며, 매 슬라이스를 TDD(`RED -> GREEN -> REFACTOR`)와 검증 명령으로 독립 확인합니다. 한 기능을 DB부터 화면까지 얇게 관통하는 엄밀한 의미의 수직 슬라이스(Vertical Slice)와는 구분합니다.

## Slice 1: 계약 스키마 & 도메인 순수 로직 (TDD)
- [x] T-101: `backend/src/daypilot/schemas/models.py`에 핵심 Enum 3종 및 요청·응답 Pydantic 모델 정의
- [x] T-102: `backend/tests/test_domain_tdd.py`에 시간 충돌 경계값(끝점 접촉 vs 1분 겹침, 소수 초 올림), 마감일 검증, 일괄 정리 2단계 확인 임계치(`2` vs `3`) 실패 테스트 선작성
- [x] T-103: `backend/src/daypilot/domain/scheduler.py` 구현으로 도메인 단위 테스트 전부 통과

## Slice 2: PostgreSQL 리포지토리 & 멀티테넌트 · 동시성 원자성
- [x] T-201: `backend/src/daypilot/infra/db.py`에 `AsyncConnectionPool` 및 `${DAYPILOT_DB_SCHEMA}` 4개 테이블 자동 초기화 구현
- [x] T-202: `backend/src/daypilot/infra/repository.py`에 `user_id` 소유권 검증(`PermissionError`) 및 `pending_confirmations` 조건부 원자적 결재 구현

## Slice 3: LangChain v1 플래너 에이전트 & FastAPI 라우터
- [x] T-301: `backend/src/daypilot/agents/planner_agent.py`에 `create_agent` + `@tool` 기반 듀얼 모드(`deterministic` / `llm`) 분해 및 SSE 브리핑 구현
- [x] T-302: `backend/src/daypilot/api/app.py`에 REST 9개 + SSE 1개 엔드포인트 및 `401 / 403 / 409` 예외 매핑 구현
- [x] T-303: `backend/tests/test_api_auth_and_concurrency.py`로 실제 PostgreSQL 통합 테스트 및 `asyncio.gather` 6중 동시 결재 원자성 검증

## Slice 4: 풀스택 계약 동기화 & React 19 대시보드
- [x] T-401: `frontend/src/types/api.ts` 및 `scripts/check_api_types.py` 작성 후 계약 일치 `exit 0` 확인
- [x] T-402: `frontend/src/api/client.ts` 및 5대 UI 컴포넌트(`GoalDecomposerCard`, `KanbanBoard`, `TimeBlockConflictPanel`, `DailyBriefingDrawer`, `BulkConfirmModal`) + `App.tsx` 구현
- [x] T-403: `npx tsc --noEmit` 및 `npm run build` 프로덕션 번들링 검증

## Slice 5: 3대 코딩 에이전트 하네스 · 가드레일 · MCP 서버
- [x] T-501: `scripts/agent_guards/pre_tool_guard.py` 및 `stop_quality_gate.py` 트리플 어댑터 구현
- [x] T-502: `tools/daypilot_dev_mcp.py` (`MCPServer`) 3대 인스펙터 도구 구현 및 `.mcp.json`, `.claude/`, `.codex/`, `.agents/` 바인딩 완비
- [x] T-503: `backend/tests/test_agent_guards_and_mcp.py` 및 `legacy/test_characterize_legacy.py` 전수 통과 검증
