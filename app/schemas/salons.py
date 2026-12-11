from pydantic import BaseModel, Field, ConfigDict

class SalonCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    address: str = Field(min_length=2, max_length=255)
    phone: str = Field(min_length=2, max_length=30)
    cancellation_notice_hours: int | None = Field(default=None, ge=0)

class SalonResponse(BaseModel):
    id: int = Field(gt=0)
    name: str = Field(min_length=2, max_length=150)
    address: str = Field(min_length=2, max_length=255)
    phone: str = Field(min_length=2, max_length=30)
    cancellation_notice_hours: int | None = Field(default=None, ge=0)

    model_config = ConfigDict(from_attributes=True)

class SalonUpdate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    address: str = Field(min_length=2, max_length=255)
    phone: str = Field(min_length=2, max_length=30)
    cancellation_notice_hours: int | None = Field(default=None, ge=0)
