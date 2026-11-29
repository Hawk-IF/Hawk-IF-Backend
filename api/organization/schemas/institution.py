from pydantic import BaseModel , Field
from typing import Optional

from api.core.schemas import BaseSystemSchema

from api.core.constants import MEDIUM_CHAR_SIZE , SHORT_CHAR_SIZE
from api.core.schemas import PaginationSchema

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
    pass