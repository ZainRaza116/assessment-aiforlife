from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

# revision identifiers, used by Alembic.
revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
	op.create_table(
		"user",
		sa.Column("id", sa.String(length=36), primary_key=True),
		sa.Column("role", sa.String(length=16), nullable=False, server_default="user"),
		sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
		sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
	)

	op.create_table(
		"event",
		sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
		sa.Column("user_id", sa.String(length=36), nullable=False),
		sa.Column("source_id", sa.String(length=64), nullable=False),
		sa.Column("event_id", sa.String(length=36), nullable=False),
		sa.Column("type", sa.String(length=16), nullable=False),
		sa.Column("ts", sa.DateTime(timezone=True), nullable=False),
		sa.Column("payload", JSONB, nullable=False),
		sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
		sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
	)
	op.create_index("ix_event_user_id", "event", ["user_id"])
	op.create_index("ix_event_ts", "event", ["ts"])
	op.create_index(
		"ux_event_user_source_event",
		"event",
		["user_id", "source_id", "event_id"],
		unique=True,
	)

	op.create_table(
		"plan",
		sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
		sa.Column("user_id", sa.String(length=36), nullable=False),
		sa.Column("date", sa.Date, nullable=False),
		sa.Column("actions", JSONB, nullable=False),
		sa.Column("rationale", JSONB, nullable=False),
		sa.Column("confidence", sa.String(length=8), nullable=False),
		sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
		sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
	)
	op.create_index("ix_plan_user_id", "plan", ["user_id"])
	op.create_index("ix_plan_date", "plan", ["date"])
	op.create_index("ux_plan_user_date", "plan", ["user_id", "date"], unique=True)


def downgrade() -> None:
	op.drop_index("ux_plan_user_date", table_name="plan")
	op.drop_index("ix_plan_date", table_name="plan")
	op.drop_index("ix_plan_user_id", table_name="plan")
	op.drop_table("plan")

	op.drop_index("ux_event_user_source_event", table_name="event")
	op.drop_index("ix_event_ts", table_name="event")
	op.drop_index("ix_event_user_id", table_name="event")
	op.drop_table("event")

	op.drop_table("user")
