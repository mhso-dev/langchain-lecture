"""Student workbench. TODOs deliberately stop; no completed answers imported.
Import from the postgres directory: from starter.experiments import ...
Compare with answers/experiments.py only after recording your own prediction.
"""
from lab import connect
import psycopg


def change_name(member_id, new_name):
    """M11: bind values; observe inside transaction; roll back."""
    with connect() as conn:
        # TODO 1: SELECT display_name WHERE member_id=%s, (member_id,)
        with conn.transaction():
            # TODO 2: UPDATE with two bound values; SELECT to observe
            # TODO 3: raise psycopg.Rollback() to restore
            raise NotImplementedError('M11: 값 바인딩과 rollback을 작성하세요')
        # TODO 4: SELECT outside transaction; compare with original


def reject_invalid_input(sql):
    """M12: use only your local lab SQL, one failure at a time."""
    with connect() as conn:
        try:
            with conn.transaction():
                raise NotImplementedError('M12: conn.execute(sql)을 작성하세요')
        except psycopg.IntegrityError as exc:
            # TODO: save exc.sqlstate, then SELECT 1 after rollback
            pass


def failed_payment():
    """M13: one transaction must contain both changes."""
    with connect() as conn:
        # TODO: record original seats_left
        try:
            with conn.transaction():
                # TODO: decrement session 1; insert an invalid negative payment
                raise NotImplementedError('M13: 두 SQL을 같은 transaction에 작성하세요')
        except psycopg.errors.CheckViolation:
            pass
        # TODO: compare original/current seats and confirm no payment row


def observe_visibility():
    """M14: two connection objects, not merely two cursors."""
    with connect() as a, connect() as b:
        assert a.info.backend_pid != b.info.backend_pid
        # TODO: store original district; A transaction; B transaction
        # TODO: A SELECT before B update / before B commit / after B commit
        # TODO: finally restore district with B
        raise NotImplementedError('M14: 타임라인을 먼저 종이에 작성하세요')


def book_last_seat(conn, session_id, member_id, reservation_id, request_key):
    """M15: call from TWO connections. Test fixture session 9001 has one seat."""
    with conn.transaction():
        # TODO: UPDATE ... WHERE seats_left>0 RETURNING seats_left
        # TODO: if no row, return 'sold_out'
        # TODO: INSERT reservation using parameters, then commit by leaving block
        raise NotImplementedError('M15: 검사와 차감을 한 UPDATE로 작성하세요')
    # TODO: caller coordinates two threads, observes pg_blocking_pids,
    # and deletes fixture reservations then session in finally.


def retry_request(request_key):
    """M16: retry with seed-000001; compare seats before/after rejection."""
    # TODO: transaction contains decrement and insert with existing request key
    # TODO: catch psycopg.errors.UniqueViolation OUTSIDE transaction
    # TODO: query the existing request; compare its payload, return its ID
    raise NotImplementedError('M16: 중복 삽입 실패가 차감도 되돌리는지 확인하세요')


async def read_with_pool():
    """M17: notebook calls `await read_with_pool()`."""
    from psycopg_pool import AsyncConnectionPool
    from lab import dsn
    pool=AsyncConnectionPool(dsn(), min_size=2,max_size=2,open=False)
    # TODO: await pool.open(), await pool.wait()
    try:
        # TODO: async with pool.connection(); await conn.execute(); await fetchone()
        # TODO: gather 12 tasks, count distinct backend PIDs, force error then read 42
        raise NotImplementedError('M17: 대여/반납과 오류 회복을 작성하세요')
    finally:
        await pool.close()
