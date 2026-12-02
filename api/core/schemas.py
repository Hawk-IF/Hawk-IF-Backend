from typing import Generic, TypeVar
from uuid import UUID

from pydantic import BaseModel, Field

from api.core.constants import PAGE_SIZE

ListData = TypeVar("DT")

class BaseSystemSchema(BaseModel):
    id : UUID
    
class PaginationSchema(BaseModel):
    limit : int= Field(
        default=PAGE_SIZE,
        le=50,
        gt=0,
        examples=[
            10,20,25
        ],
        title="limite de items que a api vai retornar"
    )
    
    offset : int= Field(
        default=0,
        ge=0,
        examples=[
            10,20,30
        ],
        title="Quantidade de items que vão ser pulados para a proxima consulta"
    )
    
class ResponseListSchema(
    BaseModel,
    Generic[ListData]
):
    total : int = Field(ge=0)
    data : list[ListData]