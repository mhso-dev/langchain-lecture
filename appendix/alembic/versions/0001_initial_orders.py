"""0001: 초기 주문 원장 테이블 생성 (Baseline)"""

from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "settlement_orders",
        sa.Column("order_id", sa.String(length=32), primary_key=True),
        sa.Column("customer_id", sa.String(length=64), nullable=False),
        sa.Column("amount_krw", sa.Integer(), nullable=False),
    )
    op.execute(
        "INSERT INTO settlement_orders (order_id, customer_id, amount_krw) "
        "VALUES ('ORD-101', 'user_alice', 28500), ('ORD-102', 'user_bob', 64000)"
    )


def downgrade() -> None:
    op.drop_table("settlement_orders")
