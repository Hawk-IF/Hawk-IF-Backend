from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from api.core.constants import MEDIUM_CHAR_SIZE
from api.core.schemas import BaseSystemSchema, PaginationSchema
from api.organization.schemas.campus import SimpleCampusSchema


class SectionCreate(BaseModel):
    name: str = Field(
        min_length=1,
        max_length=MEDIUM_CHAR_SIZE
    )


class SectionUpdate(SectionCreate):
    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=MEDIUM_CHAR_SIZE
    )


class SectionRead(BaseSystemSchema):
    name: str
    campus: SimpleCampusSchema

class SectionFilter(PaginationSchema):
    name: str | None = None
    pass

class SimpleSectionSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
