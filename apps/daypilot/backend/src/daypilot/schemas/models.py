"""DayPilot 핵심 입출력 계약 모델 및 보편 언어 Enum 정의 (schemas -> 최하위 계층)."""

from __future__ import annotations

from datetime import date, datetime
from enum import StrEnum
from typing import Literal
from zoneinfo import ZoneInfo

from pydantic import BaseModel, Field, field_validator, model_validator

KST = ZoneInfo("Asia/Seoul")


def ensure_kst_datetime(value: datetime) -> datetime:
    """타임존이 없는(naive) 시각을 거부하고 Asia/Seoul(KST)로 정규화한다."""
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("모든 시각은 타임존이 포함된 ISO-8601 형식(예: +09:00)이어야 합니다.")
    return value.astimezone(KST)


class TaskStatus(StrEnum):
    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"


class TaskPriority(StrEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class ConfirmationStatus(StrEnum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class GoalDecomposeRequest(BaseModel):
    goal_title: str = Field(..., min_length=2, max_length=200)
    target_date: date
    daily_focus_hours: float = Field(default=4.0, ge=0.5, le=16.0)


class SuggestedSubtask(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    priority: TaskPriority = TaskPriority.MEDIUM
    estimated_minutes: int = Field(default=60, ge=10, le=480)
    due_date: date


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    priority: TaskPriority = TaskPriority.MEDIUM
    estimated_minutes: int = Field(default=45, ge=5, le=480)
    due_date: date | None = None
    goal_id: str | None = None


class TaskRead(BaseModel):
    id: str
    user_id: str
    goal_id: str | None = None
    title: str
    status: TaskStatus
    priority: TaskPriority
    estimated_minutes: int
    due_date: date | None = None
    created_at: datetime


class TaskStatusUpdate(BaseModel):
    status: TaskStatus


class GoalDecomposeResponse(BaseModel):
    goal_id: str
    goal_title: str
    tasks: list[TaskRead]
    agent_mode: str


class TimeBlockCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    start_at: datetime
    end_at: datetime
    task_id: str | None = None

    @field_validator("start_at", "end_at")
    @classmethod
    def _validate_tz(cls, v: datetime) -> datetime:
        return ensure_kst_datetime(v)

    @model_validator(mode="after")
    def _validate_interval(self) -> TimeBlockCreate:
        if self.end_at <= self.start_at:
            raise ValueError("TimeBlock 불변식 위반: end_at은 반드시 start_at보다 뒤여야 합니다.")
        return self


class TimeBlockRead(BaseModel):
    id: str
    user_id: str
    task_id: str | None = None
    title: str
    start_at: datetime
    end_at: datetime
    created_at: datetime


class ConflictItem(BaseModel):
    existing_block_id: str
    existing_title: str
    existing_start_at: datetime
    existing_end_at: datetime
    overlap_minutes: int


class TimeBlockCheckResponse(BaseModel):
    block: TimeBlockRead
    has_conflict: bool
    conflicts: list[ConflictItem]


class ConfirmationRead(BaseModel):
    id: str
    user_id: str
    action_type: str
    target_count: int
    reason: str
    status: ConfirmationStatus
    created_at: datetime
    resolved_at: datetime | None = None


class BulkClearRequest(BaseModel):
    include_unfinished: bool = False
    reason: str = ""


class BulkClearResponse(BaseModel):
    deleted_count: int
    requires_confirmation: bool
    confirmation: ConfirmationRead | None = None


class ConfirmationResolveRequest(BaseModel):
    decision: Literal["approve", "reject"]


class BriefingRequest(BaseModel):
    focus_date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
