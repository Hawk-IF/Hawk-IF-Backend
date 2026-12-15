from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from api.core.schemas import BaseSystemSchema, PaginationSchema


class FloorCreate(BaseModel):
    number: int = Field(
        default=0,
        ge=0,
        le=20,
    )
    section_id: UUID


class FloorUpdate(FloorCreate):
    number: int | None = Field(
        default=None,
        ge=0,
        le=20,
    )
    section_id: UUID | None = Field(default=None)


class FloorRead(BaseSystemSchema):
    number: int
    section_id: UUID

class FloorFilter(PaginationSchema):
    number: int | None = Field(default=None, ge=0, le=20)
    section_id: UUID | None = None

class SimpleSectionSchema(BaseSystemSchema):
    model_config = ConfigDict(from_attributes=True)
    name : str
    
class SimpleFloorSectionSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    number : int
    section : SimpleSectionSchema