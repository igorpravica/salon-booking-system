from pydantic import BaseModel, Field, ConfigDict

class BarberCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)

class BarberResponse(BaseModel):
    id: int = Field(gt=0)
    name: str = Field(min_length=2, max_length=100)
    is_active: bool

    model_config = ConfigDict(from_attributes=True)

class BarberUpdate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    is_active: bool