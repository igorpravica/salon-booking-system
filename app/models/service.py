from sqlalchemy import String, Integer, ForeignKey, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.barber_service import barber_services
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.salon import Salon
    from app.models.barber import Barber
    from app.models.appointment_service import AppointmentService

class Service(Base):
    __tablename__ = "services"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    salon_id: Mapped[int] = mapped_column(ForeignKey("salons.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    price: Mapped[int] = mapped_column(Integer, nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    salon: Mapped["Salon"] = relationship(back_populates="services")
    barbers: Mapped[list["Barber"]] = relationship(
        secondary=barber_services,
        back_populates="services"
    )

    appointment_services: Mapped[list["AppointmentService"]] = relationship(back_populates="service")