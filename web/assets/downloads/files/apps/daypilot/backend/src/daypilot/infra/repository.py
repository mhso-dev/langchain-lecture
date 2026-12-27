"""DayPilot PostgreSQL 리포지토리 — 멀티테넌트 격리(403) 및 일괄 정리 원자적 동시성 제어(409)."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Literal
from uuid import UUID, uuid4

from psycopg import sql
from psycopg.types.json import Jsonb
from psycopg_pool import AsyncConnectionPool

from daypilot.domain.scheduler import detect_time_conflicts, requires_bulk_confirmation
from daypilot.schemas.models import (
    BulkClearRequest,
    BulkClearResponse,
    ConfirmationRead,
    ConfirmationStatus,
    GoalDecomposeRequest,
    KST,
    SuggestedSubtask,
    TaskCreate,
    TaskPriority,
    TaskRead,
    TaskStatus,
    TimeBlockCheckResponse,
    TimeBlockCreate,
    TimeBlockRead,
)

TASK_COLS = "id, user_id, goal_id, title, status, priority, estimated_minutes, due_date, created_at"
BLOCK_COLS = "id, user_id, task_id, title, start_at, end_at, created_at"
CONF_COLS = "id, user_id, action_type, target_task_ids, reason, status, created_at, resolved_at"


class NotFoundError(LookupError):
    """요청한 리소스 ID가 존재하지 않을 때 발생한다."""


class ConfirmationConflictError(RuntimeError):
    """이미 결재 처리된 Confirmation에 중복·동시 요청이 유입될 때 발생한다."""


def _parse_uuid(raw_id: str, label: str = "ID") -> UUID:
    try:
        return UUID(str(raw_id).strip())
    except (ValueError, TypeError, AttributeError) as exc:
        raise NotFoundError(f"유효하지 않은 {label} 형식입니다: {raw_id}") from exc


def _row_to_task(row: tuple) -> TaskRead:
    return TaskRead(
        id=str(row[0]),
        user_id=row[1],
        goal_id=str(row[2]) if row[2] else None,
        title=row[3],
        status=TaskStatus(row[4]),
        priority=TaskPriority(row[5]),
        estimated_minutes=int(row[6]),
        due_date=row[7],
        created_at=row[8].astimezone(KST),
    )


def _row_to_block(row: tuple) -> TimeBlockRead:
    return TimeBlockRead(
        id=str(row[0]),
        user_id=row[1],
        task_id=str(row[2]) if row[2] else None,
        title=row[3],
        start_at=row[4].astimezone(KST),
        end_at=row[5].astimezone(KST),
        created_at=row[6].astimezone(KST),
    )


def _row_to_confirmation(row: tuple) -> ConfirmationRead:
    target_ids = row[3] if isinstance(row[3], list) else []
    return ConfirmationRead(
        id=str(row[0]),
        user_id=row[1],
        action_type=row[2],
        target_count=len(target_ids),
        reason=row[4],
        status=ConfirmationStatus(row[5]),
        created_at=row[6].astimezone(KST),
        resolved_at=row[7].astimezone(KST) if row[7] else None,
    )


class DayPilotRepository:
    def __init__(self, pool: AsyncConnectionPool, schema: str) -> None:
        self.pool = pool
        self.schema = schema
        self._s = sql.Identifier(schema)

    async def create_goal_with_tasks(
        self,
        user_id: str,
        req: GoalDecomposeRequest,
        subtasks: Sequence[SuggestedSubtask],
    ) -> tuple[str, list[TaskRead]]:
        goal_uuid = uuid4()
        created_tasks: list[TaskRead] = []
        insert_task_q = sql.SQL(
            f"INSERT INTO {{}}.tasks (id, user_id, goal_id, title, status, priority, estimated_minutes, due_date) "
            f"VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING {TASK_COLS}"
        ).format(self._s)

        async with self.pool.connection() as conn, conn.transaction(), conn.cursor() as cur:
            await cur.execute(
                sql.SQL(
                    "INSERT INTO {}.goals (id, user_id, goal_title, target_date, daily_focus_hours) "
                    "VALUES (%s, %s, %s, %s, %s)"
                ).format(self._s),
                (goal_uuid, user_id, req.goal_title, req.target_date, req.daily_focus_hours),
            )
            for item in subtasks:
                await cur.execute(
                    insert_task_q,
                    (uuid4(), user_id, goal_uuid, item.title, TaskStatus.TODO.value, item.priority.value, item.estimated_minutes, item.due_date),
                )
                row = await cur.fetchone()
                assert row is not None
                created_tasks.append(_row_to_task(row))
        return str(goal_uuid), created_tasks

    async def list_tasks(self, user_id: str) -> list[TaskRead]:
        async with self.pool.connection() as conn, conn.cursor() as cur:
            await cur.execute(
                sql.SQL(f"SELECT {TASK_COLS} FROM {{}}.tasks WHERE user_id = %s ORDER BY created_at ASC").format(self._s),
                (user_id,),
            )
            return [_row_to_task(r) for r in await cur.fetchall()]

    async def create_task(self, user_id: str, req: TaskCreate) -> TaskRead:
        goal_uuid = _parse_uuid(req.goal_id, "goal_id") if req.goal_id is not None and req.goal_id != "" else None
        async with self.pool.connection() as conn, conn.transaction(), conn.cursor() as cur:
            if goal_uuid is not None:
                await cur.execute(sql.SQL("SELECT user_id FROM {}.goals WHERE id = %s").format(self._s), (goal_uuid,))
                goal_row = await cur.fetchone()
                if goal_row is None:
                    raise NotFoundError("존재하지 않는 goal_id입니다.")
                if goal_row[0] != user_id:
                    raise PermissionError("타 사용자의 상위 목표(goal_id)를 참조할 수 없습니다.")

            await cur.execute(
                sql.SQL(
                    f"INSERT INTO {{}}.tasks (id, user_id, goal_id, title, status, priority, estimated_minutes, due_date) "
                    f"VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING {TASK_COLS}"
                ).format(self._s),
                (uuid4(), user_id, goal_uuid, req.title, TaskStatus.TODO.value, req.priority.value, req.estimated_minutes, req.due_date),
            )
            row = await cur.fetchone()
            assert row is not None
            return _row_to_task(row)

    async def update_task_status(self, user_id: str, task_id: str, new_status: TaskStatus) -> TaskRead:
        t_uuid = _parse_uuid(task_id, "task_id")
        async with self.pool.connection() as conn, conn.transaction(), conn.cursor() as cur:
            await cur.execute(sql.SQL("SELECT user_id FROM {}.tasks WHERE id = %s").format(self._s), (t_uuid,))
            owner_row = await cur.fetchone()
            if owner_row is None:
                raise NotFoundError(f"Task를 찾을 수 없습니다: {task_id}")
            if owner_row[0] != user_id:
                raise PermissionError("타 사용자의 Task 상태를 변경할 수 없습니다.")

            await cur.execute(
                sql.SQL(f"UPDATE {{}}.tasks SET status = %s WHERE id = %s AND user_id = %s RETURNING {TASK_COLS}").format(self._s),
                (new_status.value, t_uuid, user_id),
            )
            updated = await cur.fetchone()
            assert updated is not None
            return _row_to_task(updated)

    async def bulk_clear_tasks(self, user_id: str, req: BulkClearRequest) -> BulkClearResponse:
        async with self.pool.connection() as conn, conn.transaction(), conn.cursor() as cur:
            if not req.include_unfinished:
                await cur.execute(
                    sql.SQL("DELETE FROM {}.tasks WHERE user_id = %s AND status = 'DONE'").format(self._s),
                    (user_id,),
                )
                return BulkClearResponse(deleted_count=cur.rowcount or 0, requires_confirmation=False, confirmation=None)

            await cur.execute(
                sql.SQL("SELECT id, status FROM {}.tasks WHERE user_id = %s ORDER BY created_at ASC").format(self._s),
                (user_id,),
            )
            rows = await cur.fetchall()
            unfinished_ids = [str(r[0]) for r in rows if r[1] in (TaskStatus.TODO.value, TaskStatus.IN_PROGRESS.value)]
            all_ids = [str(r[0]) for r in rows]

            if not requires_bulk_confirmation(len(unfinished_ids)):
                await cur.execute(sql.SQL("DELETE FROM {}.tasks WHERE user_id = %s").format(self._s), (user_id,))
                return BulkClearResponse(deleted_count=cur.rowcount or 0, requires_confirmation=False, confirmation=None)

            reason = req.reason.strip() or f"미완료 할일 {len(unfinished_ids)}건 포함 총 {len(all_ids)}건 일괄 삭제 승인 요청"
            await cur.execute(
                sql.SQL(
                    f"INSERT INTO {{}}.pending_confirmations (id, user_id, action_type, target_task_ids, reason, status) "
                    f"VALUES (%s, %s, %s, %s, %s, 'PENDING') RETURNING {CONF_COLS}"
                ).format(self._s),
                (uuid4(), user_id, "BULK_CLEAR_TASKS", Jsonb(all_ids), reason),
            )
            conf_row = await cur.fetchone()
            assert conf_row is not None
            return BulkClearResponse(deleted_count=0, requires_confirmation=True, confirmation=_row_to_confirmation(conf_row))

    async def resolve_confirmation(
        self,
        user_id: str,
        confirmation_id: str,
        decision: Literal["approve", "reject"],
    ) -> ConfirmationRead:
        c_uuid = _parse_uuid(confirmation_id, "confirmation_id")
        next_status = ConfirmationStatus.APPROVED.value if decision == "approve" else ConfirmationStatus.REJECTED.value

        async with self.pool.connection() as conn, conn.transaction(), conn.cursor() as cur:
            await cur.execute(
                sql.SQL(
                    f"UPDATE {{}}.pending_confirmations SET status = %s, resolved_at = NOW() "
                    f"WHERE id = %s AND user_id = %s AND status = 'PENDING' RETURNING {CONF_COLS}"
                ).format(self._s),
                (next_status, c_uuid, user_id),
            )
            updated = await cur.fetchone()
            if updated is None:
                await cur.execute(
                    sql.SQL("SELECT user_id, status FROM {}.pending_confirmations WHERE id = %s").format(self._s),
                    (c_uuid,),
                )
                existing = await cur.fetchone()
                if existing is None:
                    raise NotFoundError(f"승인 요청을 찾을 수 없습니다: {confirmation_id}")
                if existing[0] != user_id:
                    raise PermissionError("타 사용자의 승인 요청을 결재할 수 없습니다.")
                raise ConfirmationConflictError("이미 결재 완료되었거나 동시 처리된 승인 요청입니다.")

            if decision == "approve":
                target_uuids = [UUID(tid) for tid in (updated[3] or [])]
                if target_uuids:
                    await cur.execute(
                        sql.SQL("DELETE FROM {}.tasks WHERE user_id = %s AND id = ANY(%s)").format(self._s),
                        (user_id, target_uuids),
                    )
            return _row_to_confirmation(updated)

    async def list_time_blocks(self, user_id: str) -> list[TimeBlockRead]:
        async with self.pool.connection() as conn, conn.cursor() as cur:
            await cur.execute(
                sql.SQL(f"SELECT {BLOCK_COLS} FROM {{}}.time_blocks WHERE user_id = %s ORDER BY start_at ASC").format(self._s),
                (user_id,),
            )
            return [_row_to_block(r) for r in await cur.fetchall()]

    async def create_time_block_and_check(self, user_id: str, req: TimeBlockCreate) -> TimeBlockCheckResponse:
        task_uuid = _parse_uuid(req.task_id, "task_id") if req.task_id is not None and req.task_id != "" else None
        async with self.pool.connection() as conn, conn.transaction(), conn.cursor() as cur:
            if task_uuid is not None:
                await cur.execute(sql.SQL("SELECT user_id FROM {}.tasks WHERE id = %s").format(self._s), (task_uuid,))
                task_row = await cur.fetchone()
                if task_row is None:
                    raise NotFoundError("존재하지 않는 task_id입니다.")
                if task_row[0] != user_id:
                    raise PermissionError("타 사용자의 할일(task_id)을 참조할 수 없습니다.")

            await cur.execute(
                sql.SQL(f"SELECT {BLOCK_COLS} FROM {{}}.time_blocks WHERE user_id = %s ORDER BY start_at ASC").format(self._s),
                (user_id,),
            )
            existing_blocks = [_row_to_block(r) for r in await cur.fetchall()]
            conflicts = detect_time_conflicts(req.start_at, req.end_at, existing_blocks)

            await cur.execute(
                sql.SQL(
                    f"INSERT INTO {{}}.time_blocks (id, user_id, task_id, title, start_at, end_at) "
                    f"VALUES (%s, %s, %s, %s, %s, %s) RETURNING {BLOCK_COLS}"
                ).format(self._s),
                (uuid4(), user_id, task_uuid, req.title, req.start_at, req.end_at),
            )
            row = await cur.fetchone()
            assert row is not None
            created = _row_to_block(row)
        return TimeBlockCheckResponse(block=created, has_conflict=bool(conflicts), conflicts=conflicts)
