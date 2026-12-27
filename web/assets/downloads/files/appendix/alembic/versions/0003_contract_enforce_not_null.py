"""0003: [Contract 단계] 구버전 writer 잔여 NULL 최종 재백필 후 NOT NULL 및 양수 CHECK 제약 확정"""

from alembic import op
import sqlalchemy as sa

revision = "0003_contract"
down_revision = "0002_expand"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 0002 백필 이후 Dual-write 전환 완료 직전까지 구버전 서버가 INSERT한 잔여 NULL 행을 최종 보정
    op.execute(
        "UPDATE settlement_orders "
        "SET currency = COALESCE(currency, 'KRW'), amount_minor = COALESCE(amount_minor, amount_krw) "
        "WHERE currency IS NULL OR amount_minor IS NULL"
    )
    op.alter_column("settlement_orders", "currency", existing_type=sa.String(length=8), nullable=False)
    op.alter_column("settlement_orders", "amount_minor", existing_type=sa.BigInteger(), nullable=False)
    op.create_check_constraint("ck_amount_minor_positive", "settlement_orders", "amount_minor > 0")


def downgrade() -> None:
    op.drop_constraint("ck_amount_minor_positive", "settlement_orders", type_="check")
    op.alter_column("settlement_orders", "amount_minor", existing_type=sa.BigInteger(), nullable=True)
    op.alter_column("settlement_orders", "currency", existing_type=sa.String(length=8), nullable=True)
