from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.barber import Barber
    from app.models.service import Service
    from app.models.client import Client
    from app.models.appointment import Appointment
    from app.models.salon_working_hours import SalonWorkingHours

class Salon(Base):
    __tablename__ = "salons"

    id: Mapped[int]= mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    address: Mapped[str] = mapped_column(String(255), nullable=False)
    phone: Mapped[str] = mapped_column(String(30), nullable=False)
    cancellation_notice_hours: Mapped[int | None] = mapped_column(Integer, nullable=True, default=None)

    barbers: Mapped[list["Barber"]] = relationship(back_populates="salon")
    services: Mapped[list["Service"]] = relationship(back_populates="salon")
    clients: Mapped[list["Client"]] = relationship(back_populates="salon")
    appointments: Mapped[list["Appointment"]] = relationship(back_populates="salon")
    salon_working_hours: Mapped[list["SalonWorkingHours"]] = relationship(back_populates="salon")