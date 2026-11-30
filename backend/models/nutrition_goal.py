from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger, ForeignKey, Numeric,
    TIMESTAMP, text, UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column
from backend.models.user import Base


class NutritionGoal(Base):
    __tablename__ = "nutrition_goals"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            name="uq_nutrition_goals_user"
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )

    daily_calories: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        server_default=text("2000.00")
    )

    daily_protein: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        server_default=text("100.00")
    )

    daily_carbs: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        server_default=text("250.00")
    )

    daily_fat: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        server_default=text("65.00")
    )

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )

    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        server_onupdate=text("CURRENT_TIMESTAMP")
    )
