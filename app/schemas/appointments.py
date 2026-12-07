from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Annotated

class AppointmentCreate(BaseModel):
    salon_id: int = Field(gt=0)
    client_id: int = Field(gt=0)
    barber_id: int = Field(gt=0)
    start_at: datetime
    service_ids: list[Annotated[int, Field(gt=0)]] = Field(min_length=1)

    @field_validator("start_at")
    @classmethod
    def validate_start_at(cls, value):
        if value <= datetime.now():
            raise ValueError("Appointment must be in the future")

        return value

class AppointmentServiceResponse(BaseModel):
    id: int = Field(gt=0)
    service_id: int = Field(gt=0)
    price_at_booking: int = Field(gt=0)
    duration_at_booking: int = Field(gt=0)

    model_config = ConfigDict(from_attributes=True)

class AppointmentResponse(BaseModel):
    id: int = Field(gt=0)
    salon_id: int = Field(gt=0)
    client_id: int = Field(gt=0)
    barber_id: int = Field(gt=0)
    start_at: datetime
    end_at: datetime
    status: str
    services: list[AppointmentServiceResponse]
    total_price: int = Field(gt=0)

    model_config = ConfigDict(from_attributes=True)
