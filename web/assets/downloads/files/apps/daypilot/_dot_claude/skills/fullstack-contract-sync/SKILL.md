---
name: fullstack-contract-sync
description: FastAPI Pydantic 모델(backend/src/daypilot/schemas/models.py)과 React TypeScript 타입(frontend/src/types/api.ts) 사이의 JSON 계약을 동기화하고 검증할 때 사용합니다.
---

# 풀스택 API 계약 동기화 스킬 (`fullstack-contract-sync`)

백엔드 스키마 또는 프론트엔드 API 타입을 추가·변경할 때 드리프트(런타임 `undefined` 참조, Enum 오타, 카멜/스네이크 혼용)를 구현 직후에 잡아냅니다.

## 1. 동기화 원칙
1. **백엔드 정본 우선**: `backend/src/daypilot/schemas/models.py`의 Pydantic 모델과 `StrEnum`(`TaskStatus`, `TaskPriority`, `ConfirmationStatus`)을 먼저 확정합니다.
2. **필드명 1:1 일치 (`snake_case`)**: 별도 alias 변환기를 두지 않고 백엔드 JSON 직렬화 키와 `frontend/src/types/api.ts` 인터페이스 속성명을 정확히 일치시킵니다.
3. **핵심 검증 대상 심볼**:
   - Enum: `TaskStatus`, `TaskPriority`, `ConfirmationStatus`
   - 인터페이스/모델: `TaskRead`, `TimeBlockRead`, `ConfirmationRead`, `GoalDecomposeResponse`
4. **런타임 가드 동반 갱신**: 응답 타입(`*Read`, `*Response`, `BriefingSummaryPayload`)을 바꾸면 `frontend/src/api/guards.ts`의 가드도 함께 고칩니다. 가드는 계약 타입의 모든 필드를 요구하므로 누락하면 `tsc --noEmit`이 컴파일 오류로 알려 줍니다(`any`·비검증 `as` 단언으로 우회 금지).

## 2. 표준 검증 절차
1. 계약 검사 스크립트를 실행합니다:
   ```bash
   python3 scripts/check_api_types.py
   ```
2. 불일치 항목(누락 필드, 여분 필드, Enum 리터럴 차이)이 출력되면 양쪽 파일을 즉시 수정해 재실행합니다.
3. 프론트엔드 컴파일러와 백엔드 테스트를 연이어 실행해 런타임 영향까지 확인합니다:
   ```bash
   cd frontend && npx tsc --noEmit
   PYTHONPATH=backend/src uv run pytest backend/tests -q
   ```
