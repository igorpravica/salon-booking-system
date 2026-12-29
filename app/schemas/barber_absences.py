from pydantic import BaseModel, Field, ConfigDict, model_validator
from datetime import datetime

class BarberAbsenceCreate(BaseModel):
    start_at: datetime
    end_at: datetime
    reason: str | None = None

    @model_validator(mode="after")
    def validate_barber_absence(self):
        if self.start_at >= self.end_at:
            raise ValueError("Start date and time must be before end date and time")

        return self

class BarberAbsenceUpdate(BaseModel):
    start_at: datetime
    end_at: datetime
    reason: str | None = None

    @model_validator(mode="after")
    def validate_barber_absence(self):
        if self.start_at >= self.end_at:
            raise ValueError("Start date and time must be before end date and time")

        return self

class BarberAbsenceResponse(BaseModel):
    id: int = Field(gt=0)
    barber_id: int = Field(gt=0)
    start_at: datetime
    end_at: datetime
    reason: str | None = None

    model_config = ConfigDict(from_attributes=True)