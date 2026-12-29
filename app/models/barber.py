from sqlalchemy import String, Integer, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.barber_service import barber_services
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.salon import Salon
    from app.models.service import Service
    from app.models.appointment import Appointment
    from app.models.barber_working_hours import BarberWorkingHours
    from app.models.barber_break import BarberBreak
    from app.models.barber_absence import BarberAbsence

class Barber(Base):
    __tablename__ = "barbers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    salon_id: Mapped[int] = mapped_column(ForeignKey("salons.id"),nullable=False) #frkey
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    salon: Mapped["Salon"] = relationship(back_populates="barbers")
    services: Mapped[list["Service"]] = relationship(
        secondary=barber_services,
        back_populates="barbers"
    )
    appointments: Mapped[list["Appointment"]] = relationship(back_populates="barber")

    barber_working_hours: Mapped[list["BarberWorkingHours"]] = relationship(back_populates="barber")
    barber_breaks: Mapped[list["BarberBreak"]] = relationship(back_populates="barber")
    barber_absences: Mapped[list["BarberAbsence"]] = relationship(back_populates="barber")