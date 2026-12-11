from multiprocessing.managers import rebuild_as_list

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import service, appointment
from app.models.appointment import Appointment
from app.schemas.appointments import AppointmentResponse, AppointmentCreate
from app.models.appointment_service import AppointmentService
from app.models.salon import Salon
from app.models.client import Client
from app.models.barber import Barber
from app.models.service import Service
from datetime import timedelta, datetime

router = APIRouter(
    prefix="/appointments",
    tags=["Appointments"],
)

@router.get("/{salon_id}", response_model=list[AppointmentResponse])
def get_appointments(salon_id: int, db: Session = Depends(get_db)):
    termini=db.query(Appointment).filter(Appointment.salon_id==salon_id).all()
    return termini

@router.post("/", status_code=201, response_model=AppointmentResponse)
def create_appointment(appointment: AppointmentCreate, db: Session = Depends(get_db)):
    salon=db.query(Salon).filter(Salon.id==appointment.salon_id).first()
    if salon is None: #provera da li salon koji je klijent poslao uopste postoji
        raise HTTPException(status_code=404, detail="Salon not found")

    klijent=db.query(Client).filter(
        Client.id==appointment.client_id,
        Client.salon_id==appointment.salon_id).first()
    if klijent is None: #provera da li klijent pripada salonu u kom pokusava da zakaze
        raise HTTPException(status_code=404, detail="Client not found")

    frizer=db.query(Barber).filter(
        Barber.id==appointment.barber_id,
        Barber.salon_id==appointment.salon_id,
        Barber.is_active==True
    ).first()
    if frizer is None: #provera da li odabrani frizer postoji i pripada salonu, jel aktivan
        raise HTTPException(status_code=404, detail="Barber not found or not active")

    if len(set(appointment.service_ids)) != len(appointment.service_ids):
        raise HTTPException(
            status_code=400,
            detail="Duplicate services are not allowed"
        )
    usluge=db.query(Service).filter(
        Service.id.in_(appointment.service_ids),
        Service.salon_id==appointment.salon_id,
        Service.is_active==True).all()
    if len(appointment.service_ids)!=len(usluge): #provera usluga jel pripadaju salonu
        raise HTTPException(status_code=404,
                            detail="One or more services not found in this salon")

    sve_usluge_frizera=all(usluga in frizer.services for usluga in usluge)
    if not sve_usluge_frizera: #provera da li frizer pruza izabrane usluge
        raise HTTPException(status_code=400,
                            detail="Barber does not provide one or more selected services")

    ukupna_cena=sum(usluga.price for usluga in usluge)

    ukupno_trajanje=sum(usluga.duration_minutes for usluga in usluge)

    end_at=appointment.start_at + timedelta(minutes=ukupno_trajanje)

    appointment_services=[]
    for usluga in usluge:
        novi_objekat=AppointmentService(
            service_id=usluga.id,
            price_at_booking=usluga.price,
            duration_at_booking=usluga.duration_minutes
        )
        appointment_services.append(novi_objekat)

    novi_termin=Appointment(
        salon_id=appointment.salon_id,
        client_id=appointment.client_id,
        barber_id=appointment.barber_id,
        start_at=appointment.start_at,
        end_at=end_at,
        services=appointment_services,
        total_price=ukupna_cena
    )

    postojeci_termin = db.query(Appointment).filter(
        Appointment.barber_id == appointment.barber_id,
        Appointment.status == "scheduled",
        Appointment.start_at < end_at,
        Appointment.end_at > appointment.start_at
    ).first()

    if postojeci_termin is not None:
        raise HTTPException(
            status_code=409,
            detail="Barber is already booked for this time"
        )

    db.add(novi_termin)
    db.commit()
    db.refresh(novi_termin)

    return novi_termin

@router.patch("/{salon_id}/{appointment_id}/cancel", response_model=AppointmentResponse)
def cancel_appointment(salon_id: int, appointment_id: int, db: Session = Depends(get_db)):
    termin = db.query(Appointment).filter(Appointment.salon_id==salon_id,
                                          Appointment.id==appointment_id).first()
    if termin is None:
        raise HTTPException(status_code=404, detail="Appointment not found")
    if termin.status != "scheduled":
        raise HTTPException(status_code=409, detail="Appointment cannot be cancelled")

    cancellation_notice_hours = termin.salon.cancellation_notice_hours
    time_until_appointment = termin.start_at-datetime.now()
    if cancellation_notice_hours is not None:
        cancellation_limit = timedelta(hours=cancellation_notice_hours)
        if time_until_appointment < cancellation_limit:
            raise HTTPException(status_code=409, detail="Cancellation deadline has passed")

    termin.status="cancelled"
    db.commit()
    db.refresh(termin)
    return termin

@router.patch("/{salon_id}/{appointment_id}/complete", response_model=AppointmentResponse)
def complete_appointment(salon_id: int, appointment_id: int, db: Session = Depends(get_db)):
    termin=db.query(Appointment).filter(Appointment.salon_id==salon_id,
                                        Appointment.id==appointment_id).first()
    if termin is None:
        raise HTTPException(status_code=404, detail="Appointment not found")

    if termin.status!="scheduled":
        raise HTTPException(status_code=409, detail="Appointment cannot be completed")

    if termin.end_at>datetime.now():
        raise HTTPException(status_code=409, detail="Appointment cannot be completed")

    termin.status="completed"
    db.commit()
    db.refresh(termin)
    return termin

@router.patch("/{salon_id}/{appointment_id}/no-show", response_model=AppointmentResponse)
def mark_no_show(salon_id: int, appointment_id: int, db: Session = Depends(get_db)):
    termin=db.query(Appointment).filter(Appointment.salon_id==salon_id,
                                        Appointment.id==appointment_id).first()
    if termin is None:
        raise HTTPException(status_code=404, detail="Appointment not found")

    if termin.status!="scheduled":
        raise HTTPException(status_code=409, detail="Appointment cannot be marked as no-show")

    if termin.end_at>datetime.now():
        raise HTTPException(status_code=409, detail="Appointment cannot be marked as no-show")

    termin.status = "no_show"
    db.commit()
    db.refresh(termin)
    return termin
