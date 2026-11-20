from uuid import UUID

from pydantic import BaseModel , Field

from core.schemas import BaseSystemSchema
from core.constants import MEDIUM_CHAR_SIZE


class SectionCreate(BaseModel):
    name: str = Field(
        min_length=1,
        max_length=MEDIUM_CHAR_SIZE
    )
    campus_id: UUID


class SectionUpdate(SectionCreate):
    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=MEDIUM_CHAR_SIZE
    )
    campus_id: UUID | None = Field(default=None)


class SectionRead(BaseSystemSchema):
    name: str
    campus_id: UUID
