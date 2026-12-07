from fastapi import APIRouter, Depends,HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import barber
from app.schemas.barbers import BarberCreate, BarberResponse, BarberUpdate
from app.models.barber import Barber
from app.schemas.salons import SalonResponse
from app.models.service import Service
from app.schemas.services import ServiceResponse

router = APIRouter(
    prefix="/barbers",
    tags=["Barbers"],
)

@router.post("/", status_code=201, response_model=BarberResponse)
def add_barber(barber: BarberCreate, db: Session = Depends(get_db)):
    novi_frizer=Barber(name=barber.name, salon_id=barber.salon_id)
    db.add(novi_frizer)
    db.commit()
    db.refresh(novi_frizer)
    return novi_frizer

@router.get("/", response_model=list[BarberResponse])
def get_barbers(db: Session = Depends(get_db)):
    frizeri=db.query(Barber).filter(Barber.is_active==True).all()
    return frizeri

@router.put("/{barber_id}", response_model=BarberResponse)
def update_barber(barber_id: int, barber: BarberUpdate, db: Session = Depends(get_db)):
    frizer = db.query(Barber).filter(Barber.id == barber_id).first()

    if frizer is None:
        raise HTTPException(status_code=404, detail="Barber not found")

    frizer.name = barber.name
    frizer.is_active = barber.is_active


    db.commit()
    db.refresh(frizer)
    return frizer

@router.delete("/{barber_id}")
def delete_barber(barber_id:int, db: Session = Depends(get_db)):
    frizer=db.query(Barber).filter(Barber.id == barber_id).first()
    if frizer is None:
        raise HTTPException(status_code=404, detail="Barber not found")
    db.delete(frizer)
    db.commit()
    return { "message": "Barber deleted successfully" }

@router.get("/{barber_id}/salon", response_model=SalonResponse)
def get_barber_salon(barber_id: int, db: Session = Depends(get_db)):
    barber=db.query(Barber).filter(Barber.id == barber_id).first()
    if barber is None:
        raise HTTPException(status_code=404, detail="Barber not found")
    return barber.salon

@router.post("/{barber_id}/services/{service_id}")
def assign_service_to_barber(barber_id:int, service_id: int, db: Session = Depends(get_db)):
    barber = db.query(Barber).filter(Barber.id == barber_id).first()
    service = db.query(Service).filter(Service.id == service_id).first()

    if barber is None:
        raise HTTPException(status_code=404, detail="Barber not found")
    if service is None:
        raise HTTPException(status_code=404, detail="Service not found")

    if barber.salon_id != service.salon_id:
        raise HTTPException(status_code=400,detail="Barber and service must belong to the same salon")

    if service in barber.services:
        raise HTTPException(status_code=409, detail="Service is already assigned to this barber")

    barber.services.append(service)
    db.commit()
    return {"message": "Service assigned to barber successfully"}

@router.get("/{barber_id}/services", response_model=list[ServiceResponse])
def get_barber_services(barber_id: int, db: Session = Depends(get_db)):
    barber=db.query(Barber).filter(Barber.id == barber_id).first()
    if barber is None:
        raise HTTPException(status_code=404, detail="Barber not found")
    return barber.services