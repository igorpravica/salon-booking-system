from sqlalchemy import Integer, ForeignKey, Boolean, Time, CheckConstraint, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from datetime import time
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.salon import Salon

class SalonWorkingHours(Base):
    __tablename__ = "salon_working_hours"
    __table_args__ = (
        CheckConstraint("day_of_week >= 0 AND day_of_week <= 6"),
        UniqueConstraint("salon_id", "day_of_week"),
        CheckConstraint(
            "(is_closed = 1 AND opening_time IS NULL AND closing_time IS NULL) "
            "OR "
            "(is_closed = 0 AND opening_time IS NOT NULL AND closing_time IS NOT NULL "
            "AND opening_time < closing_time)"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    salon_id: Mapped[int] = mapped_column(Integer, ForeignKey("salons.id"), nullable=False)
    day_of_week: Mapped[int] = mapped_column(Integer, nullable= False)
    opening_time: Mapped[time | None] = mapped_column(Time, nullable= True)
    closing_time: Mapped[time | None] = mapped_column(Time, nullable= True)
    is_closed: Mapped[bool] = mapped_column(Boolean, nullable= False, default= False)

    salon: Mapped["Salon"] = relationship(back_populates="salon_working_hours")
