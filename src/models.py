from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Text, func
from sqlalchemy import text as sql_text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

PRIORITIES = "('P1','P2','P3','P4')"


class Base(DeclarativeBase):
    pass


class Category(Base):
    __tablename__ = "categories"
    id: Mapped[int] = mapped_column(primary_key=True)
    category: Mapped[str] = mapped_column(Text, unique=True)
    team: Mapped[str] = mapped_column(Text)


class Ticket(Base):
    __tablename__ = "tickets"
    id: Mapped[int] = mapped_column(primary_key=True)
    external_id: Mapped[str | None] = mapped_column(Text, unique=True)
    source: Mapped[str] = mapped_column(Text)
    text: Mapped[str] = mapped_column(Text)
    dept: Mapped[str] = mapped_column(Text)
    vip: Mapped[bool] = mapped_column(server_default=sql_text("false"))
    label_category_id: Mapped[int | None] = mapped_column(ForeignKey("categories.id"))
    label_priority: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        CheckConstraint("source IN ('easy','hard','api')", name="ck_tickets_source"),
        CheckConstraint(f"label_priority IN {PRIORITIES}", name="ck_tickets_label_priority"),
    )


class EvalRun(Base):
    __tablename__ = "eval_runs"
    id: Mapped[int] = mapped_column(primary_key=True)
    test_set: Mapped[str] = mapped_column(Text)
    model: Mapped[str] = mapped_column(Text)
    prompt_version: Mapped[str] = mapped_column(Text)
    num_tickets: Mapped[int]
    num_failed: Mapped[int]
    cat_acc: Mapped[float | None]
    priority_acc: Mapped[float | None]
    team_acc: Mapped[float | None]
    ran_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        CheckConstraint("test_set IN ('easy','hard')", name="ck_eval_runs_test_set"),
        CheckConstraint("num_failed BETWEEN 0 AND num_tickets", name="ck_eval_runs_num_failed"),
        CheckConstraint("cat_acc BETWEEN 0 AND 1", name="ck_eval_runs_cat_acc"),
        CheckConstraint("priority_acc BETWEEN 0 AND 1", name="ck_eval_runs_priority_acc"),
        CheckConstraint("team_acc BETWEEN 0 AND 1", name="ck_eval_runs_team_acc"),
    )


class Prediction(Base):
    __tablename__ = "predictions"
    id: Mapped[int] = mapped_column(primary_key=True)
    ticket_id: Mapped[int] = mapped_column(ForeignKey("tickets.id"))
    eval_run_id: Mapped[int | None] = mapped_column(ForeignKey("eval_runs.id"))
    status: Mapped[str] = mapped_column(Text)
    category_id: Mapped[int | None] = mapped_column(ForeignKey("categories.id"))
    base_priority: Mapped[str | None] = mapped_column(Text)
    has_deadline: Mapped[bool | None]
    priority: Mapped[str | None] = mapped_column(Text)
    reasoning: Mapped[str | None] = mapped_column(Text)
    error_msg: Mapped[str | None] = mapped_column(Text)
    model: Mapped[str] = mapped_column(Text)
    prompt_version: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        CheckConstraint("status IN ('ok','failed')", name="ck_predictions_status"),
        CheckConstraint(f"base_priority IN {PRIORITIES}", name="ck_predictions_base_priority"),
        CheckConstraint(f"priority IN {PRIORITIES}", name="ck_predictions_priority"),
        # an ok row must have the full model output
        CheckConstraint(
            "status = 'failed' OR (category_id IS NOT NULL AND base_priority IS NOT NULL "
            "AND has_deadline IS NOT NULL AND priority IS NOT NULL)",
            name="ck_predictions_ok_has_output",
        ),
        # error_msg is set exactly when the row failed
        CheckConstraint(
            "(status = 'failed') = (error_msg IS NOT NULL)",
            name="ck_predictions_error_msg",
        ),
    )
