"""0002: [Expand 단계] 다통화 정산을 위한 nullable 컬럼 추가 및 무중단 백필"""

from alembic import op
import sqlalchemy as sa

revision = "0002_expand"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("settlement_orders", sa.Column("currency", sa.String(length=8), nullable=True))
    op.add_column("settlement_orders", sa.Column("amount_minor", sa.BigInteger(), nullable=True))
    # 기존 구버전 서버가 살아 있는 상태에서 안전하게 기존 행을 백필(Backfill)
    op.execute(
        "UPDATE settlement_orders SET currency = 'KRW', amount_minor = amount_krw "
        "WHERE currency IS NULL OR amount_minor IS NULL"
    )


def downgrade() -> None:
    op.drop_column("settlement_orders", "amount_minor")
    op.drop_column("settlement_orders", "currency")
