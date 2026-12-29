from fastapi import APIRouter, Depends,HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.barber_working_hours import BarberWorkingHours
from app.schemas.barber_working_hours import BarberWorkingHoursResponse, BarberWorkingHoursUpdate
from app.models.barber_break import BarberBreak
from app.schemas.barber_breaks import BarberBreakCreate, BarberBreakResponse, BarberBreakUpdate
from app.models.barber_absence import BarberAbsence
from app.schemas.barber_absences import BarberAbsenceCreate, BarberAbsenceUpdate, BarberAbsenceResponse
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
    novi_frizer=Barber(name=barber.name,
                       salon_id=barber.salon_id)

    for dan in range(7):
        radno_vreme_frizera=BarberWorkingHours(
            day_of_week=dan,
            is_closed=True
        )
        novi_frizer.barber_working_hours.append(radno_vreme_frizera)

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

@router.get("/{barber_id}/working-hours", response_model=list[BarberWorkingHoursResponse])
def get_barber_working_hours(barber_id: int, db: Session = Depends(get_db)):
    frizer=db.query(Barber).filter(Barber.id == barber_id).first()
    if frizer is None:
        raise HTTPException(status_code=404, detail="Barber not found")

    radno_vreme_frizera=db.query(BarberWorkingHours).filter(
        BarberWorkingHours.barber_id == frizer.id
    ).order_by(BarberWorkingHours.day_of_week).all()

    return radno_vreme_frizera

@router.put("/{barber_id}/working-hours/{day_of_week}", response_model=BarberWorkingHoursResponse)
def barber_working_hours_update(barber_id: int, day_of_week: int,
                                barber_working_hours: BarberWorkingHoursUpdate,
                                db: Session = Depends(get_db)):
    frizer=db.query(Barber).filter(Barber.id == barber_id).first()
    if frizer is None:
        raise HTTPException(status_code=404, detail="Barber not found")

    zapis=db.query(BarberWorkingHours).filter(BarberWorkingHours.barber_id==frizer.id,
                                              BarberWorkingHours.day_of_week==day_of_week).first()
    if zapis is None:
        raise HTTPException(status_code=404, detail="Working hours not found")

    zapis.opening_time=barber_working_hours.opening_time
    zapis.closing_time=barber_working_hours.closing_time
    zapis.is_closed=barber_working_hours.is_closed

    db.commit()
    db.refresh(zapis)
    return zapis

#barber breaks section
@router.post("/{barber_id}/breaks", response_model=BarberBreakResponse, status_code=201)
def create_barber_break(barber_id: int, barber_breaks: BarberBreakCreate, db: Session = Depends(get_db)):
    barber=db.query(Barber).filter(Barber.id == barber_id).first()
    if barber is None:
        raise HTTPException(status_code=404, detail="Barber not found")

    new_barber_break = BarberBreak(
        barber_id=barber_id,
        day_of_week=barber_breaks.day_of_week,
        start_time=barber_breaks.start_time,
        end_time=barber_breaks.end_time
    )

    db.add(new_barber_break)
    db.commit()
    db.refresh(new_barber_break)
    return new_barber_break

@router.get("/{barber_id}/breaks", response_model=list[BarberBreakResponse])
def get_barber_breaks(barber_id: int, db: Session = Depends(get_db)):
    barber=db.query(Barber).filter(Barber.id == barber_id).first()
    if barber is None:
        raise HTTPException(status_code=404, detail="Barber not found")

    barber_breaks=(db.query(BarberBreak).filter(BarberBreak.barber_id == barber.id).
                   order_by(BarberBreak.day_of_week, BarberBreak.start_time).all())

    return barber_breaks

@router.put("/{barber_id}/breaks/{break_id}", response_model=BarberBreakResponse)
def barber_break_update(barber_id: int, break_id: int,
                        break_data: BarberBreakUpdate, db: Session = Depends(get_db)):
    barber=db.query(Barber).filter(Barber.id == barber_id).first()
    if barber is None:
        raise HTTPException(status_code=404, detail="Barber not found")

    barber_break=db.query(BarberBreak).filter(BarberBreak.id == break_id,
                                              BarberBreak.barber_id==barber_id).first()

    if barber_break is None:
        raise HTTPException(status_code=404, detail="Break not found")

    barber_break.day_of_week=break_data.day_of_week
    barber_break.start_time=break_data.start_time
    barber_break.end_time=break_data.end_time

    db.commit()
    db.refresh(barber_break)
    return barber_break

@router.delete("/{barber_id}/breaks/{break_id}", status_code=204)
def delete_barber_break (barber_id: int, break_id: int, db: Session = Depends(get_db)):
    barber=db.query(Barber).filter(Barber.id == barber_id).first()
    if barber is None:
        raise HTTPException(status_code=404, detail="Barber not found")
    barber_break=db.query(BarberBreak).filter(BarberBreak.id == break_id,
                                              BarberBreak.barber_id==barber_id).first()
    if barber_break is None:
        raise HTTPException(status_code=404, detail="Break not found")

    db.delete(barber_break)
    db.commit()

#barber absences section
@router.post("/{barber_id}/absences", response_model=BarberAbsenceResponse, status_code=201)
def create_barber_absence(barber_id: int, absence_data: BarberAbsenceCreate,
                          db: Session = Depends(get_db)):
    barber=db.query(Barber).filter(Barber.id == barber_id).first()
    if barber is None:
        raise HTTPException(status_code=404, detail="Barber not found")

    new_barber_absence = BarberAbsence(
        barber_id=barber_id,
        start_at=absence_data.start_at,
        end_at=absence_data.end_at,
        reason=absence_data.reason
    )

    db.add(new_barber_absence)
    db.commit()
    db.refresh(new_barber_absence)
    return new_barber_absence

@router.get("/{barber_id}/absences", response_model=list[BarberAbsenceResponse])
def get_barber_absences(barber_id: int, db: Session = Depends(get_db)):
    barber=db.query(Barber).filter(Barber.id == barber_id).first()
    if barber is None:
        raise HTTPException(status_code=404, detail="Barber not found")

    absences=(db.query(BarberAbsence).filter(BarberAbsence.barber_id == barber.id).
              order_by(BarberAbsence.start_at).all())

    return absences

@router.put("/{barber_id}/absences/{absence_id}", response_model=BarberAbsenceResponse)
def barber_absence_update(barber_id: int, absence_id: int,
                          absence_data: BarberAbsenceUpdate, db: Session = Depends(get_db)):
    barber = db.query(Barber).filter(Barber.id == barber_id).first()
    if barber is None:
        raise HTTPException(status_code=404, detail="Barber not found")

    barber_absence = db.query(BarberAbsence).filter(BarberAbsence.id == absence_id,
                                                BarberAbsence.barber_id == barber_id).first()

    if barber_absence is None:
        raise HTTPException(status_code=404, detail="Absence not found")

    barber_absence.start_at = absence_data.start_at
    barber_absence.end_at = absence_data.end_at
    barber_absence.reason = absence_data.reason

    db.commit()
    db.refresh(barber_absence)
    return barber_absence

@router.delete("/{barber_id}/absences/{absence_id}", status_code=204)
def delete_barber_absence(barber_id: int, absence_id: int, db: Session = Depends(get_db)):
    barber=db.query(Barber).filter(Barber.id == barber_id).first()
    if barber is None:
        raise HTTPException(status_code=404, detail="Barber not found")
    barber_absence=db.query(BarberAbsence).filter(BarberAbsence.id == absence_id,
                                                  BarberAbsence.barber_id == barber_id).first()
    if barber_absence is None:
        raise HTTPException(status_code=404, detail="Absence not found")

    db.delete(barber_absence)
    db.commit()