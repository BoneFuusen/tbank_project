from sqlalchemy import String, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.db.base import TimestampMixin


class TripTask(Base, TimestampMixin):
    __tablename__ = "trip_tasks"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    trip_id: Mapped[int] = mapped_column(ForeignKey("trips.id", ondelete="CASCADE"), nullable=False, index=True)

    trip: Mapped["Trip"] = relationship("Trip", back_populates="tasks")  # noqa: F821

    def __repr__(self) -> str:
        return f"<TripTask id={self.id} title={self.title} completed={self.is_completed}>"
