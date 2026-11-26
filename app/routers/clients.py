from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.clients import ClientCreate, ClientResponse, ClientUpdate
from app.models.client import Client
from app.models.salon import Salon

router = APIRouter(
    prefix="/clients",
    tags=["Clients"],
)

@router.get("/{salon_id}", response_model=list[ClientResponse])
def get_clients(salon_id:int, db: Session = Depends(get_db)):
    klijenti=db.query(Client).filter(Client.salon_id == salon_id).all()
    return klijenti


@router.post("/{salon_id}", status_code=201, response_model=ClientResponse)
def add_client(salon_id: int, client: ClientCreate, db: Session = Depends(get_db)):
    salon = db.query(Salon).filter(Salon.id == salon_id).first()
    if salon is None:
        raise HTTPException(status_code=404, detail="Salon not found")

    novi_klijent = Client(
        name=client.name,
        email=client.email,
        phone=client.phone,
        salon_id=salon_id
    )

    db.add(novi_klijent)
    db.commit()
    db.refresh(novi_klijent)
    return novi_klijent

@router.get("/{salon_id}/{client_id}", response_model=ClientResponse)
def get_salon_client(salon_id: int, client_id: int, db: Session = Depends(get_db)):
    klijent=db.query(Client).filter(Client.id == client_id, Client.salon_id==salon_id).first()
    if klijent is None:
        raise HTTPException(status_code=404, detail="Client not found")
    return klijent

@router.put("/{salon_id}/{client_id}", response_model=ClientResponse)
def update_client(salon_id: int, client_id: int, client: ClientUpdate, db: Session = Depends(get_db)):
    klijent=db.query(Client).filter(Client.id == client_id, Client.salon_id==salon_id).first()
    if klijent is None:
        raise HTTPException(status_code=404, detail="Client not found")

    klijent.name=client.name
    klijent.email=client.email
    klijent.phone=client.phone

    db.commit()
    db.refresh(klijent)
    return klijent