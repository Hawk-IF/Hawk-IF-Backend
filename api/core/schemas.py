from pydantic import BaseModel , Field
from typing import Optional
from uuid import UUID

from api.core.constants import PAGE_SIZE

class BaseSystemSchema(BaseModel):
    id : UUID

class PaginationSchema(BaseModel):
    limit : Optional[int] = Field(
        default=PAGE_SIZE,
        le=50,
        gt=0,
        examples=[
            10,20,25
        ],
        title="limite de items que a api vai retornar"
    )
    
    offset : Optional[int] = Field(
        default=0,
        ge=0,
        examples=[
            10,20,30
        ],
        title="Quantidade de items que vão ser pulados para a proxima consulta"
    )