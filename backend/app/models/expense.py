from sqlalchemy import String, Float, DateTime, ForeignKey, Table, Column, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.db.base import TimestampMixin

# Таблица связи расход ↔ участники разделения (M2M)
expense_split = Table(
    "expense_split",
    Base.metadata,
    Column("expense_id", Integer, ForeignKey("expenses.id", ondelete="CASCADE"), primary_key=True),
    Column("user_id", Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
)


class Expense(Base, TimestampMixin):
    __tablename__ = "expenses"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    date: Mapped[str] = mapped_column(DateTime(timezone=True), nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False)

    trip_id: Mapped[int] = mapped_column(ForeignKey("trips.id", ondelete="CASCADE"), nullable=False, index=True)
    paid_by_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    # Связи
    trip: Mapped["Trip"] = relationship("Trip", back_populates="expenses")  # noqa: F821
    paid_by: Mapped["User"] = relationship("User", foreign_keys=[paid_by_id], lazy="selectin")  # noqa: F821
    split_with: Mapped[list["User"]] = relationship(  # noqa: F821
        "User", secondary=expense_split, lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<Expense id={self.id} amount={self.amount} category={self.category}>"
