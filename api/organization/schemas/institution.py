from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from api.core.constants import MEDIUM_CHAR_SIZE, SHORT_CHAR_SIZE
from api.core.schemas import BaseSystemSchema, PaginationSchema


class InstitutionCreate(BaseModel):
    name: str = Field(
        max_length=MEDIUM_CHAR_SIZE,
        min_length=1,
        
        examples=[
            "Instituto Federal de Educação, Ciência e Tecnologia do Rio Grande do Norte"
        ]
    )
    acronym: str = Field(
        max_length=SHORT_CHAR_SIZE,
        min_length=1,
        examples=[
            "IFRN"
        ]
    )


class InstitutionUpdate(BaseModel):
    name: Optional[str] = Field(
        default=None,
        max_length=MEDIUM_CHAR_SIZE,
        min_length=1,
        examples=[
            "Instituto Federal de Educação, Ciência e Tecnologia do Rio Grande do Norte"
        ]
    )
    acronym: Optional[str] = Field(
        default=None,
        max_length=SHORT_CHAR_SIZE,
        min_length=1,
        examples=[
            "IFRN"
        ]
    )


class InstitutionRead(BaseSystemSchema):
    name: str
    acronym: str

class FilterInstitution(PaginationSchema):
    name: str | None = None
    acronym: str | None = None
    pass

class SimpleInstitutionSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    acronym: str
