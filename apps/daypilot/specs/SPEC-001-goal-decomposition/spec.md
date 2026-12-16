# SPEC-001: AI 목표 분해 · 일정 블록 충돌 탐지 · 파괴적 일괄 정리 2단계 확인 · SSE 데일리 브리핑

- **상태**: Approved & Implemented
- **작성일**: 2026-11-28
- **관련 보편 언어**: `Goal`, `Task`, `TimeBlock`, `TaskStatus`, `TaskPriority`, `ConfirmationStatus`

## 1. 배경 및 목표
바쁜 실무자와 학습자는 추상적인 상위 목표(`Goal`)를 세우고도 당장 실행할 세부 할 일(`Task`)과 일정 블록(`TimeBlock`)으로 쪼개지 못해 실행력을 잃곤 합니다. `DayPilot`은 목표 문장과 마감일·일일 집중 가능 시간을 받아 실행 가능한 하위 할 일로 분해하고, 일정 충돌 탐지·칸반 관리·파괴적 일괄 정리 2단계 확인(Bulk Confirmation)·실시간 데일리 브리핑 스트리밍을 단일 워크스페이스에서 제공합니다.

## 2. 기능 요구사항 (EARS 5대 문법)

- **[REQ-01 | Ubiquitous]** 시스템은 항상 모든 비즈니스 API 요청에서 `X-User-Id` 헤더로 테넌트를 식별하고, 모든 시각 데이터를 타임존 인지(`Asia/Seoul`, `+09:00` KST) ISO-8601 형식으로 검증·저장해야 한다.
- **[REQ-02 | When]** WHEN 사용자가 `POST /api/goals/decompose`로 목표(`goal_title`, `target_date`, `daily_focus_hours`)를 제출하면, 시스템은 `Goal`을 저장하고 목표 마감일을 초과하지 않는 **3~4개의 실행 가능한 하위 `Task`**(`SuggestedSubtask` -> `TaskRead`, `TODO` 상태, `200 OK`)를 생성·반환해야 한다.
- **[REQ-03 | When]** WHEN 사용자가 `POST /api/time-blocks`로 신규 `TimeBlock`을 등록하면, 시스템은 `end_at > start_at` 불변식을 검증한 뒤 블록을 저장(`201 Created`)하고 동일 사용자의 기존 블록과 실제 시간이 겹치는(`cand_start < existing_end` 이고 `cand_end > existing_start`) `has_conflict: bool` 및 `conflicts: list[ConflictItem]` 경고 목록을 `TimeBlockCheckResponse`로 함께 반환해야 한다.
- **[REQ-04 | While]** WHILE 사용자의 미완료(`TODO` 또는 `IN_PROGRESS`) `Task`가 **3건 이상** 존재하는 상태에서 `include_unfinished=true`로 `POST /api/tasks/bulk-clear`가 호출되는 동안, 시스템은 즉시 삭제를 보류(`deleted_count=0`)하고 `PENDING` 상태의 `Confirmation` 레코드를 생성해 파괴적 일괄 정리 2단계 확인(Bulk Confirmation)을 요구해야 한다.
- **[REQ-05 | If/Unwanted]** IF 인증 헤더가 없거나(`401`), 타 사용자의 `Goal`/`Task`/`Confirmation`에 접근·참조하거나(`403`), 이미 확정 완료된 동일 `Confirmation`(`POST /api/confirmations/{id}/resolve`)에 중복·동시 요청이 유입되면(`409 Conflict`), 시스템은 데이터 변조 없이 즉시 해당 HTTP 오류 코드를 반환해야 한다.
- **[REQ-06 | Where]** WHERE `DAYPILOT_AGENT_MODE=deterministic`(기본값)이 설정되면 외부 유료 API 호출 없이 결정론적 LangChain v1 `create_agent` 모델로 목표 분해와 SSE 브리핑(`event: token`, `event: summary`, `event: done`)을 수행하고, `DAYPILOT_AGENT_MODE=llm` 및 `OPENAI_API_KEY`가 설정되면 `ChatOpenAI(model="gpt-6-luna")`로 구동해야 한다.
- **[REQ-07 | When]** WHEN 사용자가 `POST /api/agent/briefing/stream`을 요청하면, 시스템은 해당 사용자의 오늘 일정 블록·할 일 현황·시간 충돌 건수를 집계하여 `text/event-stream` 형식의 실시간 브리핑 청크를 스트리밍해야 한다.

## 3. 해소 완료된 명확화 이력 (Resolved Clarifications)

1. ~~`[NEEDS CLARIFICATION: 연속된 두 일정(예: 10:00~11:00 직후 11:00~12:00)을 충돌로 볼 것인가?]`~~
   - **해소 완료**: 끝점만 맞닿은 경우(`candidate_start == existing_end`)는 정상 연속 일정이므로 충돌이 **아님**(`0`분 겹침 제외, 1초 이상 교집합만 충돌).
2. ~~`[NEEDS CLARIFICATION: 일괄 삭제 시 2단계 확인을 발동하는 기준 건수는 몇 건인가?]`~~
   - **해소 완료**: 완료(`DONE`) 항목만 정리할 때나 미완료 항목이 `2건 이하`일 때는 즉시 삭제하고, `include_unfinished=true`이면서 미완료(`TODO` + `IN_PROGRESS`)가 **`3건 이상`**일 때만 `PENDING` 확인 레코드를 생성함.
3. ~~`[NEEDS CLARIFICATION: 동일 승인 ID에 더블 클릭이나 병렬 요청이 들어오면 어떻게 응답하는가?]`~~
   - **해소 완료**: PostgreSQL 원자적 조건부 `UPDATE ... WHERE status = 'PENDING' RETURNING ...`을 사용해 최초 1건만 `200 OK`, 후속 요청은 모두 `409 Conflict`를 반환함.

## 4. 수용 기준 (Acceptance Criteria)
- [x] AC-01: `10:00~11:00` 기존 블록이 있을 때 `11:00~12:00` 등록 시 `conflicts=[]`, `10:59~11:30` 등록 시 `conflicts` 1건이 반환된다.
- [x] AC-02: `demo-alice`가 생성한 `Task`나 `Confirmation`을 `demo-bob`이 변경·결재하려 하면 `403 Forbidden`이 반환된다.
- [x] AC-03: 미완료 할 일 3건 상태에서 `include_unfinished=true` 일괄 정리 시 삭제 건수 `0`, `requires_confirmation=true`, `status="PENDING"` 응답이 온다.
- [x] AC-04: 생성된 `confirmation_id`에 6개 동시 `approve` 요청을 보내면 정확히 1건만 `200`, 5건은 `409`가 반환되며 할 일이 정상 정리된다.
- [x] AC-05: `scripts/check_api_types.py`와 `npx tsc --noEmit`이 모두 오류 `0`건으로 통과한다.

### Out of Scope
- 외부 캘린더(Google Calendar, Outlook) OAuth 양방향 동기화
- 다중 사용자 팀 공유 보드 및 실시간 WebSocket 공동 편집
- 반복 일정(RRULE) 자동 전개 및 모바일 푸시 알림 발송
