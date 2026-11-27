from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    Date,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    Text,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.models.user import Base


class NutritionDiaryEntry(Base):
    __tablename__ = "nutrition_diary_entries"

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    meal_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        index=True,
    )

    meal_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    foods: Mapped[list["NutritionDiaryFood"]] = relationship(
        back_populates="entry",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class NutritionDiaryFood(Base):
    __tablename__ = "nutrition_diary_foods"

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    diary_entry_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "nutrition_diary_entries.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    food_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    grams: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
    )

    calories: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
    )

    protein: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
    )

    carbs: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
    )

    fat: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
    )

    entry: Mapped["NutritionDiaryEntry"] = relationship(
        back_populates="foods",
    )
