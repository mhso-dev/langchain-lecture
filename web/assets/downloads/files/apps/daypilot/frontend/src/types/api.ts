/**
 * DayPilot API 계약 타입 정의 (backend/src/daypilot/schemas/models.py와 이름·필드 1:1 대응).
 * 수정 시 반드시 `python3 scripts/check_api_types.py`를 실행하십시오.
 */

export type TaskStatus = 'TODO' | 'IN_PROGRESS' | 'DONE';
export type TaskPriority = 'LOW' | 'MEDIUM' | 'HIGH';
export type ConfirmationStatus = 'PENDING' | 'APPROVED' | 'REJECTED';

export interface GoalDecomposeRequest {
  goal_title: string;
  target_date: string;
  daily_focus_hours: number;
}

export interface TaskCreate {
  title: string;
  priority: TaskPriority;
  estimated_minutes: number;
  due_date?: string | null;
  goal_id?: string | null;
}

export interface TaskRead {
  id: string;
  user_id: string;
  goal_id: string | null;
  title: string;
  status: TaskStatus;
  priority: TaskPriority;
  estimated_minutes: number;
  due_date: string | null;
  created_at: string;
}

export interface TaskStatusUpdate {
  status: TaskStatus;
}

export interface GoalDecomposeResponse {
  goal_id: string;
  goal_title: string;
  tasks: TaskRead[];
  agent_mode: string;
}

export interface TimeBlockCreate {
  title: string;
  start_at: string;
  end_at: string;
  task_id?: string | null;
}

export interface TimeBlockRead {
  id: string;
  user_id: string;
  task_id: string | null;
  title: string;
  start_at: string;
  end_at: string;
  created_at: string;
}

export interface ConflictItem {
  existing_block_id: string;
  existing_title: string;
  existing_start_at: string;
  existing_end_at: string;
  overlap_minutes: number;
}

export interface TimeBlockCheckResponse {
  block: TimeBlockRead;
  has_conflict: boolean;
  conflicts: ConflictItem[];
}

export interface ConfirmationRead {
  id: string;
  user_id: string;
  action_type: string;
  target_count: number;
  reason: string;
  status: ConfirmationStatus;
  created_at: string;
  resolved_at: string | null;
}

export interface BulkClearRequest {
  include_unfinished: boolean;
  reason: string;
}

export interface BulkClearResponse {
  deleted_count: number;
  requires_confirmation: boolean;
  confirmation: ConfirmationRead | null;
}

export interface ConfirmationResolveRequest {
  decision: 'approve' | 'reject';
}

export interface BriefingRequest {
  focus_date: string;
}

export interface BriefingSummaryPayload {
  user_id: string;
  focus_date: string;
  todo_count: number;
  in_progress_count: number;
  done_count: number;
  block_count: number;
  conflict_count: number;
  top_task_title: string | null;
  agent_mode: string;
}
