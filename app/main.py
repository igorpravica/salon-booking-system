from fastapi import FastAPI
from app.database import Base, engine
from app.models.service import Service
from app.models.barber import Barber
from app.models.salon import Salon
from app.models.client import Client
from app.models.appointment import Appointment
from app.models.barber_service import barber_services
from app.models.appointment_service import AppointmentService
from app.models.salon_working_hours import SalonWorkingHours
from app.models.barber_working_hours import BarberWorkingHours
from app.models.barber_break import BarberBreak
from app.models.barber_absence import BarberAbsence
from app.routers import services, barbers, salons, clients, appointments

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Salon booking system",
    description="Backend API for hair salon appointment booking",
    version="1.0.0"
)
app.include_router(services.router)
app.include_router(barbers.router)
app.include_router(salons.router)
app.include_router(clients.router)
app.include_router(appointments.router)

@app.get("/")
def pocetna():
    return {"poruka: Dobrodosli u Salon Booking System API!"}

@app.get("/health")
def health():
    return {"status": "ok"}

