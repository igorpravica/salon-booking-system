from pydantic import BaseModel, Field, ConfigDict, model_validator
from datetime import time

class BarberWorkingHoursResponse(BaseModel):
    id: int = Field(gt=0)
    barber_id: int = Field(gt=0)
    day_of_week: int = Field(ge=0, le=6)
    opening_time: time | None = None
    closing_time: time | None = None
    is_closed: bool

    model_config = ConfigDict(from_attributes=True)

class BarberWorkingHoursUpdate(BaseModel):
    opening_time: time | None = None
    closing_time: time | None = None
    is_closed: bool

    @model_validator(mode="after")
    def validate_barber_working_hours(self):
        if self.is_closed:
            if self.opening_time is not None or self.closing_time is not None:
                raise ValueError("Closed day cannot have working hours")
        else:
            if self.opening_time is None or self.closing_time is None:
                raise ValueError("Opening and closing times are required")
            if self.opening_time >= self.closing_time:
                raise ValueError("Opening time must be before closing time")

        return self
