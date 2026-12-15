from uuid import UUID

from pydantic import BaseModel, Field

from api.core.constants import MEDIUM_CHAR_SIZE
from api.core.schemas import BaseSystemSchema, PaginationSchema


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
    campus_id: UUID

class SectionFilter(PaginationSchema):
    name: str | None = None