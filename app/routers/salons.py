from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.salon_working_hours import SalonWorkingHours
from app.schemas.salon_working_hours import SalonWorkingHoursResponse, SalonWorkingHoursUpdate
from app.schemas.salons import SalonCreate, SalonResponse, SalonUpdate
from app.models.salon import Salon
from app.schemas.barbers import BarberResponse
from app.schemas.services import ServiceResponse

router = APIRouter(
    prefix="/salons",
    tags=["Salons"],
)

@router.post("/", status_code=201, response_model=SalonResponse)
def create_salon(salon: SalonCreate, db: Session = Depends(get_db)):
    novi_salon=Salon(
        name=salon.name,
        address=salon.address,
        phone=salon.phone,
        cancellation_notice_hours=salon.cancellation_notice_hours
    )

    for dan in range(7):
        radno_vreme=SalonWorkingHours(
            day_of_week = dan,
            is_closed = True
        )
        novi_salon.salon_working_hours.append(radno_vreme)

    db.add(novi_salon)
    db.commit()
    db.refresh(novi_salon)
    return novi_salon

@router.get("/", response_model=list[SalonResponse])
def get_salons(db: Session = Depends(get_db)):
    saloni=db.query(Salon).all()
    return saloni

@router.put("/{salon_id}", response_model=SalonResponse)
def update_salon(salon_id:int, salon:SalonUpdate, db: Session = Depends(get_db)):
    izmenjen_salon=db.query(Salon).filter(Salon.id == salon_id).first()
    if izmenjen_salon is None:
        raise HTTPException(status_code=404, detail="Salon not found")

    izmenjen_salon.name=salon.name
    izmenjen_salon.address=salon.address
    izmenjen_salon.phone=salon.phone
    if "cancellation_notice_hours" in salon.model_fields_set:
        izmenjen_salon.cancellation_notice_hours=salon.cancellation_notice_hours

    db.commit()
    db.refresh(izmenjen_salon)
    return izmenjen_salon

@router.delete("/{salon_id}")
def delete_salon(salon_id:int, db: Session = Depends(get_db)):
    salon=db.query(Salon).filter(Salon.id == salon_id).first()
    if salon is None:
        raise HTTPException(status_code=404, detail="Salon not found")
    db.delete(salon)
    db.commit()
    return { "message": "Salon deleted successfully" }

@router.get("/{salon_id}/barbers", response_model=list[BarberResponse])
def get_salon_barbers(salon_id: int, db: Session = Depends(get_db)):
    salon = db.query(Salon).filter(Salon.id == salon_id).first()
    if salon is None:
        raise HTTPException(status_code=404, detail="Salon not found")
    return salon.barbers

@router.get("/{salon_id}/services", response_model=list[ServiceResponse])
def get_salon_services(salon_id: int, db: Session = Depends(get_db)):
    salon=db.query(Salon).filter(Salon.id == salon_id).first()
    if salon is None:
        raise HTTPException(status_code=404, detail="Salon not found")
    return salon.services

@router.get("/{salon_id}/working-hours", response_model=list[SalonWorkingHoursResponse])
def get_salon_working_hours(salon_id: int, db: Session = Depends(get_db)):
    salon = db.query(Salon).filter(Salon.id == salon_id).first()
    if salon is None:
        raise HTTPException(status_code=404, detail="Salon not found")

    radno_vreme = db.query(SalonWorkingHours).filter(
        SalonWorkingHours.salon_id == salon_id
    ).order_by(SalonWorkingHours.day_of_week).all()

    return radno_vreme

@router.put("/{salon_id}/working-hours/{day_of_week}", response_model=SalonWorkingHoursResponse)
def working_hours_update(salon_id: int, day_of_week: int, working_hours: SalonWorkingHoursUpdate, db: Session = Depends(get_db)):
    salon = db.query(Salon).filter(Salon.id == salon_id).first()
    if salon is None:
        raise HTTPException(status_code=404, detail="Salon not found")

    zapis=db.query(SalonWorkingHours).filter(SalonWorkingHours.salon_id==salon_id,
                                             SalonWorkingHours.day_of_week==day_of_week).first()

    if zapis is None:
        raise HTTPException(status_code=404, detail="Working hours record not found")

    zapis.opening_time=working_hours.opening_time
    zapis.closing_time=working_hours.closing_time
    zapis.is_closed=working_hours.is_closed

    db.commit()
    db.refresh(zapis)
    return zapis