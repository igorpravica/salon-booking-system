from sqlalchemy import Integer, ForeignKey, DateTime, String, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from datetime import datetime
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.barber import Barber

class BarberAbsence(Base):
    __tablename__ = "barber_absences"
    __table_args__ = (
        CheckConstraint("start_at < end_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    barber_id: Mapped[int] = mapped_column(Integer, ForeignKey("barbers.id"), nullable=False)
    start_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    end_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    reason: Mapped[str | None] = mapped_column(String, nullable=True)

    barber: Mapped["Barber"] = relationship(back_populates="barber_absences")