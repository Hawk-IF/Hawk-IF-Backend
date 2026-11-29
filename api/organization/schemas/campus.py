from uuid import UUID
from pydantic import BaseModel , Field


from api.core.constants import MEDIUM_CHAR_SIZE , SHORT_CHAR_SIZE
from api.core.schemas import BaseSystemSchema , PaginationSchema


class CampusCreate(BaseModel):
    name: str = Field(
        min_length=1,
        max_length=MEDIUM_CHAR_SIZE
    )
    acronym: str = Field(
        max_length=SHORT_CHAR_SIZE,
        min_length=1,
    )
    institution_id: UUID


class CampusUpdate(CampusCreate):
    name: str | None = Field(
        min_length=1,
        max_length=MEDIUM_CHAR_SIZE,
        default=None,
    )
    
    acronym: str | None = Field(
        max_length=SHORT_CHAR_SIZE,
        min_length=1,
        default=None
    )
    
    institution_id: UUID | None = Field(
        default=None
    )


class CampusRead(BaseSystemSchema):
    name: str
    acronym: str
    institution_id: UUID

class CampusFilter(PaginationSchema):
    institution_id : UUID | None = Field(
        default=None
    )