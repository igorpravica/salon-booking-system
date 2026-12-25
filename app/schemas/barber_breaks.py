from pydantic import BaseModel, Field, ConfigDict, model_validator
from datetime import time

class BarberBreakCreate(BaseModel):
    day_of_week: int = Field(ge=0, le=6)
    start_time: time
    end_time: time

    @model_validator(mode="after")
    def validate_barber_breaks(self):
        if self.start_time >= self.end_time:
            raise ValueError("Start time must be before end time")

        return self

class BarberBreakUpdate(BaseModel):
    day_of_week: int = Field(ge=0, le=6)
    start_time: time
    end_time: time

    @model_validator(mode="after")
    def validate_barber_breaks(self):
        if self.start_time >= self.end_time:
            raise ValueError("Start time must be before end time")

        return self

class BarberBreakResponse(BaseModel):
    id: int = Field(gt=0)
    barber_id: int = Field(gt=0)
    day_of_week: int = Field(ge=0, le=6)
    start_time: time
    end_time: time

    model_config = ConfigDict(from_attributes=True)