"""Unit 11-07 Text-to-SQL 에이전트 실습용 읽기 전용 SQLite 분석 DB 시드 및 SQL 안전성 검증기.

노트북 본문에서 110줄이 넘는 DDL·시드 튜플과 50줄짜리 정규식 검증기를 읽느라
에이전트 본론 진입이 늦어지지 않도록 공용 준비 함수와 검증 함수를 제공합니다.
"""

from __future__ import annotations

import atexit
from pathlib import Path
import re
import sqlite3
import tempfile

ANALYTICS_SCHEMA_DDL = """
CREATE TABLE customers (
    customer_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    grade TEXT NOT NULL CHECK(grade IN ('BASIC', 'PLUS', 'VIP')),
    region TEXT NOT NULL,
    joined_date TEXT NOT NULL
);
CREATE TABLE products (
    product_id TEXT PRIMARY KEY,
    product_name TEXT NOT NULL,
    category TEXT NOT NULL,
    unit_price INTEGER NOT NULL CHECK(unit_price > 0)
);
CREATE TABLE orders (
    order_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL REFERENCES customers(customer_id),
    order_date TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('DELIVERED', 'CANCELLED', 'REFUNDED')),
    delivery_type TEXT NOT NULL
);
CREATE TABLE order_items (
    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id TEXT NOT NULL REFERENCES orders(order_id),
    product_id TEXT NOT NULL REFERENCES products(product_id),
    quantity INTEGER NOT NULL CHECK(quantity > 0),
    paid_unit_price INTEGER NOT NULL CHECK(paid_unit_price > 0)
);
CREATE TABLE reviews (
    review_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id TEXT NOT NULL REFERENCES orders(order_id),
    product_id TEXT NOT NULL REFERENCES products(product_id),
    rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
    comment TEXT NOT NULL
);
"""

SEED_CUSTOMERS = [
    ("C001", "김서연", "VIP", "서울", "2025-03-10"),
    ("C002", "박민준", "PLUS", "경기", "2025-06-15"),
    ("C003", "이수빈", "VIP", "서울", "2025-08-01"),
    ("C004", "정우성", "BASIC", "인천", "2026-01-20"),
    ("C005", "최지윤", "PLUS", "서울", "2026-04-12"),
    ("C006", "한도현", "VIP", "경기", "2026-05-03"),
]

SEED_PRODUCTS = [
    ("P101", "유기농 무항생제 달걀 30구", "새벽배송", 12900),
    ("P102", "저온살균 목장우유 1L", "새벽배송", 4800),
    ("P103", "한우 1+ 불고기 400g", "새벽배송", 24900),
    ("P104", "제주 감귤 착즙주스 750ml", "새벽배송", 8900),
    ("P201", "트러플 크림 파스타 밀키트", "밀키트", 15900),
    ("P202", "부산 어묵탕 밀키트", "밀키트", 11900),
]

SEED_ORDERS = [
    ("O-1101", "C001", "2026-11-02", "DELIVERED", "새벽배송"),
    ("O-1102", "C001", "2026-11-14", "DELIVERED", "새벽배송"),
    ("O-1103", "C002", "2026-11-03", "DELIVERED", "새벽배송"),
    ("O-1104", "C002", "2026-11-19", "DELIVERED", "새벽배송"),
    ("O-1105", "C003", "2026-11-05", "DELIVERED", "새벽배송"),
    ("O-1106", "C003", "2026-11-22", "DELIVERED", "새벽배송"),
    ("O-1107", "C004", "2026-11-08", "DELIVERED", "새벽배송"),
    ("O-1108", "C005", "2026-11-11", "DELIVERED", "새벽배송"),
    ("O-1109", "C005", "2026-11-25", "DELIVERED", "새벽배송"),
    ("O-1110", "C006", "2026-11-16", "DELIVERED", "일반배송"),
    ("O-1111", "C004", "2026-11-28", "CANCELLED", "새벽배송"),
    ("O-1001", "C001", "2026-10-18", "DELIVERED", "새벽배송"),
]

SEED_ORDER_ITEMS = [
    ("O-1101", "P101", 1, 12900), ("O-1102", "P101", 2, 12900),
    ("O-1103", "P101", 1, 12900), ("O-1104", "P101", 1, 12900),
    ("O-1105", "P101", 1, 12900), ("O-1106", "P101", 1, 12900),
    ("O-1101", "P102", 2, 4800), ("O-1102", "P102", 2, 4800),
    ("O-1108", "P102", 1, 4800), ("O-1109", "P102", 2, 4800),
    ("O-1103", "P103", 1, 24900), ("O-1105", "P103", 1, 24900),
    ("O-1106", "P103", 2, 24900), ("O-1107", "P104", 2, 8900),
    ("O-1110", "P201", 2, 15900), ("O-1110", "P202", 1, 11900),
    ("O-1111", "P101", 1, 12900), ("O-1001", "P103", 1, 24900),
]

SEED_REVIEWS = [
    ("O-1101", "P101", 5, "신선하고 깨진 알 없이 새벽에 잘 도착했어요."),
    ("O-1103", "P103", 5, "고기 질이 좋아 재주문 예정입니다."),
    ("O-1108", "P102", 4, "고소하고 유통기한이 넉넉합니다."),
    ("O-1110", "P201", 3, "소스는 맛있는데 면 양이 조금 적어요."),
]

FORBIDDEN_SQL_PATTERN = re.compile(
    r"\b(DROP|DELETE|UPDATE|INSERT|ALTER|PRAGMA|ATTACH|DETACH|REPLACE|CREATE|TRUNCATE|VACUUM|REINDEX)\b",
    re.IGNORECASE,
)
LIMIT_PATTERN = re.compile(r"\bLIMIT\s+(\d+)\b", re.IGNORECASE)
MAX_ROWS = 50


def prepare_analytics_sqlite(db_path: Path | None = None) -> tuple[Path, dict[str, int]]:
    """5개 분석 테이블(고객 6·상품 6·주문 12·품목 18·리뷰 4)이 채워진 SQLite 파일 경로와 건수를 반환합니다."""
    if db_path is None:
        tmp = tempfile.TemporaryDirectory(prefix="u11_sql_lab_")
        atexit.register(tmp.cleanup)
        target = Path(tmp.name) / "fresh_analytics.db"
    else:
        target = Path(db_path).resolve()
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            target.unlink()

    conn = sqlite3.connect(target)
    cur = conn.cursor()
    cur.executescript(ANALYTICS_SCHEMA_DDL)
    cur.executemany("INSERT INTO customers VALUES (?, ?, ?, ?, ?)", SEED_CUSTOMERS)
    cur.executemany("INSERT INTO products VALUES (?, ?, ?, ?)", SEED_PRODUCTS)
    cur.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?)", SEED_ORDERS)
    cur.executemany(
        "INSERT INTO order_items (order_id, product_id, quantity, paid_unit_price) VALUES (?, ?, ?, ?)",
        SEED_ORDER_ITEMS,
    )
    cur.executemany(
        "INSERT INTO reviews (order_id, product_id, rating, comment) VALUES (?, ?, ?, ?)",
        SEED_REVIEWS,
    )
    conn.commit()
    tables = ["customers", "products", "orders", "order_items", "reviews"]
    counts = {t: int(cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]) for t in tables}
    conn.close()
    return target, counts


def open_readonly_sqlite(db_path: Path) -> sqlite3.Connection:
    """SQLite URI 모드(mode=ro)로 열어 DB 엔진 수준에서 모든 쓰기(INSERT/UPDATE/DELETE/DROP)를 차단합니다."""
    uri = f"file:{Path(db_path).resolve()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def validate_readonly_sql_core(sql: str, max_rows: int = MAX_ROWS) -> tuple[bool, str]:
    """주석 제거·단일 문장·SELECT/WITH 전용·금지어 차단·LIMIT 상한 보정을 수행합니다."""
    if not sql or not sql.strip():
        return False, "BLOCKED: 빈 SQL 문장입니다."
    cleaned = re.sub(r"--[^\n]*", " ", sql)
    cleaned = re.sub(r"/\*.*?\*/", " ", cleaned, flags=re.DOTALL).strip()
    if cleaned.endswith(";"):
        cleaned = cleaned[:-1].strip()
    if ";" in cleaned:
        return False, "BLOCKED: 세미콜론(;)을 포함한 다중 SQL 문장은 실행할 수 없습니다."
    first_word = cleaned.split()[0].upper() if cleaned.split() else ""
    if first_word not in {"SELECT", "WITH"}:
        return False, f"BLOCKED: 읽기 전용 SELECT/WITH 쿼리만 허용됩니다 (감지된 시작어: {first_word})."
    bad = FORBIDDEN_SQL_PATTERN.search(cleaned)
    if bad:
        return False, f"BLOCKED: 금지된 SQL 키워드 '{bad.group(1).upper()}'가 감지되었습니다."
    limit_match = LIMIT_PATTERN.search(cleaned)
    if not limit_match:
        cleaned = f"{cleaned} LIMIT {max_rows}"
    elif int(limit_match.group(1)) > max_rows:
        cleaned = LIMIT_PATTERN.sub(f"LIMIT {max_rows}", cleaned, count=1)
    return True, cleaned
