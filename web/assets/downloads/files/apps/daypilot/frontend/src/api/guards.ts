/**
 * 외부 JSON(`unknown`)을 API 계약 타입으로 좁히는 런타임 타입 가드 모음.
 * DayPilot 프론트엔드는 비검증 타입 단언(`as T`)을 쓰지 않는다 — HTTP·SSE 경계로 들어온 값은
 * 아래 가드를 통과한 뒤에만 `types/api.ts`의 타입으로 취급한다(가드 실패는 `ApiContractError`).
 */
import type {
  BriefingSummaryPayload,
  BulkClearResponse,
  ConfirmationRead,
  ConfirmationStatus,
  ConflictItem,
  GoalDecomposeResponse,
  TaskPriority,
  TaskRead,
  TaskStatus,
  TimeBlockCheckResponse,
  TimeBlockRead,
} from '../types/api';

export type Guard<T> = (value: unknown) => value is T;

/** 계약 타입 T의 모든 필드에 검사 함수를 요구한다. 필드가 추가·삭제되면 가드가 컴파일 오류로 알려 준다. */
type FieldChecks<T> = { [K in keyof T]-?: (value: unknown) => boolean };

export const TASK_STATUSES: readonly TaskStatus[] = ['TODO', 'IN_PROGRESS', 'DONE'];
export const TASK_PRIORITIES: readonly TaskPriority[] = ['LOW', 'MEDIUM', 'HIGH'];
const CONFIRMATION_STATUSES: readonly ConfirmationStatus[] = ['PENDING', 'APPROVED', 'REJECTED'];

export function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}

const isString = (value: unknown): value is string => typeof value === 'string';
const isNumber = (value: unknown): value is number => typeof value === 'number' && Number.isFinite(value);
const isBoolean = (value: unknown): value is boolean => typeof value === 'boolean';
const isNullableString = (value: unknown): value is string | null => value === null || isString(value);

function isOneOf<T extends string>(allowed: readonly T[]): Guard<T> {
  return (value: unknown): value is T => allowed.some((item) => item === value);
}

function shapeOf<T>(checks: FieldChecks<T>): Guard<T> {
  return (value: unknown): value is T => {
    if (!isRecord(value)) return false;
    for (const key in checks) {
      if (!checks[key](value[key])) return false;
    }
    return true;
  };
}

export function listOf<T>(guard: Guard<T>): Guard<T[]> {
  return (value: unknown): value is T[] => Array.isArray(value) && value.every((item) => guard(item));
}

function nullable<T>(guard: Guard<T>): Guard<T | null> {
  return (value: unknown): value is T | null => value === null || guard(value);
}

export const isTaskStatus = isOneOf(TASK_STATUSES);
export const isTaskPriority = isOneOf(TASK_PRIORITIES);

export const isTaskRead = shapeOf<TaskRead>({
  id: isString,
  user_id: isString,
  goal_id: isNullableString,
  title: isString,
  status: isTaskStatus,
  priority: isTaskPriority,
  estimated_minutes: isNumber,
  due_date: isNullableString,
  created_at: isString,
});

export const isGoalDecomposeResponse = shapeOf<GoalDecomposeResponse>({
  goal_id: isString,
  goal_title: isString,
  tasks: listOf(isTaskRead),
  agent_mode: isString,
});

export const isTimeBlockRead = shapeOf<TimeBlockRead>({
  id: isString,
  user_id: isString,
  task_id: isNullableString,
  title: isString,
  start_at: isString,
  end_at: isString,
  created_at: isString,
});

const isConflictItem = shapeOf<ConflictItem>({
  existing_block_id: isString,
  existing_title: isString,
  existing_start_at: isString,
  existing_end_at: isString,
  overlap_minutes: isNumber,
});

export const isTimeBlockCheckResponse = shapeOf<TimeBlockCheckResponse>({
  block: isTimeBlockRead,
  has_conflict: isBoolean,
  conflicts: listOf(isConflictItem),
});

export const isConfirmationRead = shapeOf<ConfirmationRead>({
  id: isString,
  user_id: isString,
  action_type: isString,
  target_count: isNumber,
  reason: isString,
  status: isOneOf(CONFIRMATION_STATUSES),
  created_at: isString,
  resolved_at: isNullableString,
});

export const isBulkClearResponse = shapeOf<BulkClearResponse>({
  deleted_count: isNumber,
  requires_confirmation: isBoolean,
  confirmation: nullable(isConfirmationRead),
});

export const isBriefingSummaryPayload = shapeOf<BriefingSummaryPayload>({
  user_id: isString,
  focus_date: isString,
  todo_count: isNumber,
  in_progress_count: isNumber,
  done_count: isNumber,
  block_count: isNumber,
  conflict_count: isNumber,
  top_task_title: isNullableString,
  agent_mode: isString,
});
