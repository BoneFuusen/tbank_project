from sqlalchemy import String, Float, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.db.base import TimestampMixin


class BudgetCategory(Base, TimestampMixin):
    __tablename__ = "budget_categories"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    limit: Mapped[float] = mapped_column(Float, nullable=False)
    # spent рассчитывается динамически из расходов, но кешируется здесь
    spent: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    trip_id: Mapped[int] = mapped_column(ForeignKey("trips.id", ondelete="CASCADE"), nullable=False, index=True)

    trip: Mapped["Trip"] = relationship("Trip", back_populates="budget_categories")  # noqa: F821

    def __repr__(self) -> str:
        return f"<BudgetCategory id={self.id} category={self.category} limit={self.limit}>"
