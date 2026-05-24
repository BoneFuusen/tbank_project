from sqlalchemy import Float, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.db.base import TimestampMixin


class Debt(Base, TimestampMixin):
    __tablename__ = "debts"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    amount: Mapped[float] = mapped_column(Float, nullable=False)

    trip_id: Mapped[int] = mapped_column(ForeignKey("trips.id", ondelete="CASCADE"), nullable=False, index=True)
    from_user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    to_user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    # Связи
    trip: Mapped["Trip"] = relationship("Trip", back_populates="debts")  # noqa: F821
    from_user: Mapped["User"] = relationship("User", foreign_keys=[from_user_id], lazy="selectin")  # noqa: F821
    to_user: Mapped["User"] = relationship("User", foreign_keys=[to_user_id], lazy="selectin")  # noqa: F821

    def __repr__(self) -> str:
        return f"<Debt from={self.from_user_id} to={self.to_user_id} amount={self.amount}>"
