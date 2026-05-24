from sqlalchemy import String, Float, DateTime, Text, Table, ForeignKey, Column, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.db.base import TimestampMixin

# Таблица связи поездка ↔ участники (M2M)
trip_participants = Table(
    "trip_participants",
    Base.metadata,
    Column("trip_id", Integer, ForeignKey("trips.id", ondelete="CASCADE"), primary_key=True),
    Column("user_id", Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
)


class Trip(Base, TimestampMixin):
    __tablename__ = "trips"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    start_date: Mapped[str] = mapped_column(DateTime(timezone=True), nullable=False)
    end_date: Mapped[str] = mapped_column(DateTime(timezone=True), nullable=False)
    total_budget: Mapped[float] = mapped_column(Float, nullable=False)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    # Связи
    participants: Mapped[list["User"]] = relationship(  # noqa: F821
        "User", secondary=trip_participants, lazy="selectin"
    )
    expenses: Mapped[list["Expense"]] = relationship(  # noqa: F821
        "Expense", back_populates="trip", cascade="all, delete-orphan", lazy="selectin"
    )
    budget_categories: Mapped[list["BudgetCategory"]] = relationship(  # noqa: F821
        "BudgetCategory", back_populates="trip", cascade="all, delete-orphan", lazy="selectin"
    )
    tasks: Mapped[list["TripTask"]] = relationship(  # noqa: F821
        "TripTask", back_populates="trip", cascade="all, delete-orphan", lazy="selectin"
    )
    debts: Mapped[list["Debt"]] = relationship(  # noqa: F821
        "Debt", back_populates="trip", cascade="all, delete-orphan", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<Trip id={self.id} title={self.title}>"
