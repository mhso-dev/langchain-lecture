"""Unit 11-07 읽기 전용 SQLite 분석 모듈(sql_lab) 회귀 테스트."""

from pathlib import Path
import sqlite3
import pytest

from langchain_lecture.sql_lab import (
    open_readonly_sqlite,
    prepare_analytics_sqlite,
    validate_readonly_sql_core,
)


def test_seed_counts_and_readonly_enforcement(tmp_path: Path):
    db_path, counts = prepare_analytics_sqlite(tmp_path / "analytics.db")
    assert counts == {"customers": 6, "products": 6, "orders": 12, "order_items": 18, "reviews": 4}
    with open_readonly_sqlite(db_path) as conn:
        row = conn.execute("SELECT COUNT(*) AS cnt FROM orders").fetchone()
        assert row["cnt"] == 12
        with pytest.raises(sqlite3.OperationalError):
            conn.execute("DELETE FROM orders WHERE order_id = 'O-1101'")


def test_sql_guard_blocks_writes_and_caps_limit():
    ok, q1 = validate_readonly_sql_core("SELECT * FROM orders")
    assert ok and q1.endswith("LIMIT 50")

    ok2, q2 = validate_readonly_sql_core("SELECT * FROM orders LIMIT 500;")
    assert ok2 and "LIMIT 50" in q2 and "500" not in q2

    for bad_sql in [
        "DELETE FROM orders",
        "SELECT * FROM products; DROP TABLE orders;",
        "PRAGMA table_info(customers)",
        "/* comment */ UPDATE products SET unit_price = 1",
    ]:
        ok_bad, msg = validate_readonly_sql_core(bad_sql)
        assert not ok_bad and msg.startswith("BLOCKED:")
