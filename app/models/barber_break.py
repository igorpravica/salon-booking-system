from sqlalchemy import Integer, ForeignKey, Boolean, Time, CheckConstraint, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from datetime import time
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.barber import Barber

class BarberBreak(Base):
    __tablename__ = "barber_breaks"
    __table_args__ = (
        CheckConstraint("day_of_week >= 0 AND day_of_week <= 6"),
        CheckConstraint("start_time < end_time"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    barber_id: Mapped[int] = mapped_column(Integer, ForeignKey("barbers.id"), nullable=False)
    day_of_week: Mapped[int] = mapped_column(Integer, nullable=False)
    start_time: Mapped[time | None] = mapped_column(Time, nullable=False)
    end_time: Mapped[time | None] = mapped_column(Time, nullable=False)

    barber: Mapped["Barber"] = relationship(back_populates="barber_breaks")