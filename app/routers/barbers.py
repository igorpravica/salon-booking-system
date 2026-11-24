from fastapi import APIRouter, Depends,HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.barbers import BarberCreate, BarberResponse, BarberUpdate
from app.models.barber import Barber

router = APIRouter(
    prefix="/barbers",
    tags=["Barbers"],
)

@router.post("/", status_code=201, response_model=BarberResponse)
def add_barber(barber: BarberCreate, db: Session = Depends(get_db)):
    novi_frizer=Barber(name=barber.name)
    db.add(novi_frizer)
    db.commit()
    db.refresh(novi_frizer)
    return novi_frizer

@router.get("/", response_model=list[BarberResponse])
def get_barbers(db: Session = Depends(get_db)):
    frizeri=db.query(Barber).all()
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