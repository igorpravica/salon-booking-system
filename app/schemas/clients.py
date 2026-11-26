from pydantic import BaseModel, Field, ConfigDict

class ClientCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    email: str = Field(min_length=2, max_length=255)
    phone: str = Field(min_length=2, max_length=30)

class ClientResponse(BaseModel):
    id: int = Field(gt=0)
    name: str = Field(min_length=2, max_length=150)
    email: str = Field(min_length=2, max_length=255)
    phone: str = Field(min_length=2, max_length=30)
    salon_id: int = Field(gt=0)

    model_config = ConfigDict(from_attributes=True)

class ClientUpdate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    email: str = Field(min_length=2, max_length=255)
    phone: str = Field(min_length=2, max_length=30)