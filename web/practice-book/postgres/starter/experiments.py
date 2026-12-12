"""Editable observation experiments. Predict first; modify for the extension task. Every temporary change is rolled back or cleaned in finally."""
import asyncio, json, threading, time
from concurrent.futures import ThreadPoolExecutor
import psycopg
from psycopg_pool import AsyncConnectionPool
from lab import connect, dsn


def constraint_checks():
    attempts=[('unique',"INSERT INTO studios VALUES(1,'중복','성수')",'23505'),
              ('foreign_key',"INSERT INTO classes VALUES(9001,999,'테스트','wood',1000)",'23503'),
              ('check',"UPDATE sessions SET seats_left=-1 WHERE session_id=1",'23514'),
              ('not_null',"UPDATE members SET email=NULL WHERE member_id=1",'23502')]
    result={}
    with connect() as conn:
        for name,sql,expected in attempts:
            try:
                with conn.transaction(): conn.execute(sql)
            except psycopg.IntegrityError as exc:
                result[name]=exc.sqlstate
                assert exc.sqlstate==expected
            else: raise AssertionError(f'{name}: rejection missing')
        result['connection_recovered']=conn.execute('SELECT 1').fetchone()[0]==1
    return result


def rollback_demo():
    with connect() as conn:
        before=conn.execute('SELECT seats_left FROM sessions WHERE session_id=1').fetchone()[0]
        try:
            with conn.transaction():
                conn.execute('UPDATE sessions SET seats_left=seats_left-1 WHERE session_id=1')
                conn.execute("INSERT INTO payments VALUES(990001,1,now(),'charge',-1,'rollback-demo')")
        except psycopg.errors.CheckViolation as exc: code=exc.sqlstate
        after=conn.execute('SELECT seats_left FROM sessions WHERE session_id=1').fetchone()[0]
        orphan=conn.execute('SELECT COUNT(*) FROM payments WHERE payment_id=990001').fetchone()[0]
        assert before==after and orphan==0
        return {'before':before,'after':after,'payment_rows':orphan,'sqlstate':code,'rolled_back':True}


def visibility_demo():
    # READ COMMITTED: one transaction, two SELECT statements can see different commits.
    with connect() as a,connect() as b:
        original=b.execute('SELECT district FROM studios WHERE studio_id=1').fetchone()[0]
        try:
            with a.transaction():
                a.execute('SET TRANSACTION ISOLATION LEVEL READ COMMITTED')
                first=a.execute('SELECT district FROM studios WHERE studio_id=1').fetchone()[0]
                with b.transaction():
                    b.execute("UPDATE studios SET district='관측용 변경' WHERE studio_id=1")
                    hidden=a.execute('SELECT district FROM studios WHERE studio_id=1').fetchone()[0]
                second=a.execute('SELECT district FROM studios WHERE studio_id=1').fetchone()[0]
            assert first==hidden==original and second=='관측용 변경'
            return {'two_distinct_connections':a.info.backend_pid!=b.info.backend_pid,'before':first,'uncommitted_visible':hidden!=first,'after_commit':second}
        finally: b.execute('UPDATE studios SET district=%s WHERE studio_id=1',(original,))


def last_seat_demo():
    # Conditional UPDATE performs the check while holding the row lock.
    # Every booking writer must follow this same protocol; direct inserts bypass it.
    acquired=threading.Event(); release=threading.Event(); started=threading.Event()
    details={}; trace=[]
    with connect() as observer:
        observer.execute("INSERT INTO sessions VALUES(9001,1,'2026-08-01 14:00+09',1,1)")
        def book(label,member_id,rid):
            with connect() as conn:
                details[label]=conn.info.backend_pid
                if label=='B': started.set()
                with conn.transaction():
                    row=conn.execute('UPDATE sessions SET seats_left=seats_left-1 WHERE session_id=9001 AND seats_left>0 RETURNING seats_left').fetchone()
                    if label=='A':
                        acquired.set()
                        if not release.wait(8): raise TimeoutError('observer did not release A')
                    if row is None:
                        trace.append(label+': sold_out');return 'sold_out'
                    conn.execute("INSERT INTO reservations VALUES(%s,9001,%s,%s,'confirmed',now(),35000)",(rid,member_id,'race-'+label))
                trace.append(label+': committed');return 'committed'
        try:
            with ThreadPoolExecutor(max_workers=2) as executor:
                fa=executor.submit(book,'A',239,990001)
                assert acquired.wait(6),'A did not lock row'
                fb=executor.submit(book,'B',240,990002)
                assert started.wait(6),'B did not start'
                blocked=False
                try:
                    deadline=time.monotonic()+3
                    while time.monotonic()<deadline:
                        pids=observer.execute('SELECT pg_blocking_pids(%s)',(details['B'],)).fetchone()[0]
                        if details['A'] in pids: blocked=True;break
                        time.sleep(.02)
                    assert blocked,'actual database blocking was not observed'
                finally: release.set()
                outcomes=[fa.result(timeout=8),fb.result(timeout=8)]
            seats=observer.execute('SELECT seats_left FROM sessions WHERE session_id=9001').fetchone()[0]
            bookings=observer.execute('SELECT COUNT(*) FROM reservations WHERE session_id=9001').fetchone()[0]
            assert outcomes==['committed','sold_out'] and seats==0 and bookings==1
            assert details['A']!=details['B']
            return {'connection_pids':details,'blocking_observed':blocked,'outcomes':outcomes,'seats_left':seats,'reservations':bookings,'trace':trace}
        finally:
            release.set()
            with observer.transaction():
                observer.execute('DELETE FROM reservations WHERE session_id=9001')
                observer.execute('DELETE FROM sessions WHERE session_id=9001')


def retry_demo():
    with connect() as conn:
        before=conn.execute('SELECT seats_left FROM sessions WHERE session_id=1').fetchone()[0]
        try:
            with conn.transaction():
                conn.execute('UPDATE sessions SET seats_left=seats_left-1 WHERE session_id=1 AND seats_left>0')
                # Existing request key is a replay. Its transaction must lose the decrement.
                conn.execute("INSERT INTO reservations VALUES(990003,1,240,'seed-000001','confirmed',now(),35000)")
        except psycopg.errors.UniqueViolation: rejected=True
        else: raise AssertionError('duplicate request accepted')
        after=conn.execute('SELECT seats_left FROM sessions WHERE session_id=1').fetchone()[0]
        existing=conn.execute('SELECT reservation_id FROM reservations WHERE request_key=%s',('seed-000001',)).fetchone()[0]
        assert before==after and existing==1
        return {'duplicate_rejected':rejected,'before':before,'after':after,'existing_reservation':existing}


async def pool_demo():
    pool=AsyncConnectionPool(dsn(),min_size=2,max_size=2,open=False,kwargs={'autocommit':True},timeout=5)
    await pool.open(); await pool.wait()
    try:
        async def read(i):
            async with pool.connection() as conn:
                async with conn.transaction():
                    await conn.execute('SELECT pg_sleep(0.03)')
                    cur=await conn.execute('SELECT COUNT(*) FROM members')
                    return conn.info.backend_pid,(await cur.fetchone())[0]
        rows=await asyncio.gather(*(read(i) for i in range(12)))
        try:
            async with pool.connection() as conn:
                async with conn.transaction(): await conn.execute('SELECT 1/0')
        except psycopg.errors.DivisionByZero: recovered_error=True
        async with pool.connection() as conn:
            cur=await conn.execute('SELECT 42')
            recovered=(await cur.fetchone())[0]
        pids=sorted({pid for pid,_ in rows})
        assert len(pids)==2 and all(count==240 for _,count in rows) and recovered==42
        result={'tasks':len(rows),'physical_connections':len(pids),'all_counts_240':True,'error_caught':recovered_error,'next_query':recovered}
    finally: await pool.close()
    result['pool_closed']=pool.closed
    return result


def binding_demo():
    with connect() as conn:
        member_id=1
        before=conn.execute('SELECT display_name FROM members WHERE member_id=%s',(member_id,)).fetchone()[0]
        # A quote is ordinary data with parameter binding. No executable payload is used.
        new_name="O'Clay 합성회원"
        with conn.transaction():
            conn.execute('UPDATE members SET display_name=%s WHERE member_id=%s',(new_name,member_id))
            inside=conn.execute('SELECT display_name FROM members WHERE member_id=%s',(member_id,)).fetchone()[0]
            raise_rollback=psycopg.Rollback()
            raise raise_rollback
        after=conn.execute('SELECT display_name FROM members WHERE member_id=%s',(member_id,)).fetchone()[0]
        assert inside==new_name and before==after
        return {'inside':inside,'restored':after,'unchanged_after_rollback':before==after}
