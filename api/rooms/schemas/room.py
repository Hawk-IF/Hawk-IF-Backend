from uuid import UUID

from pydantic import BaseModel, Field

from api.core.constants import MEDIUM_CHAR_SIZE
from api.core.schemas import BaseSystemSchema, PaginationSchema

from api.organization.schemas.floor import SimpleFloorSectionSchema

from api.rooms.enums import RoomsStatus, RoomsTypes


class RoomCreate(BaseModel):
    name: str | None = Field(default=None,max_length=MEDIUM_CHAR_SIZE)
    number: int = Field(ge=1)
    status: RoomsStatus = RoomsStatus.INACCESSIBLE
    type: RoomsTypes = RoomsTypes.CLASSROOM
    capacity: int | None = Field(default=None, ge=1)
    description: str | None = None
    floor_id: UUID


class RoomUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=MEDIUM_CHAR_SIZE)
    number: int | None = Field(default=None, ge=1)
    status: RoomsStatus | None = None
    type: RoomsTypes | None = None
    capacity: int | None = Field(default=None, ge=1)
    description: str | None = None
    floor_id: UUID | None = None


class RoomRead(BaseSystemSchema):
    number: int
    status: RoomsStatus
    capacity: int | None
    floor : SimpleFloorSectionSchema

class RoomDetail(BaseSystemSchema):
    name: str = Field(min_length=1, max_length=MEDIUM_CHAR_SIZE)
    number: int = Field(ge=1)
    status: RoomsStatus = RoomsStatus.INACCESSIBLE
    type: RoomsTypes = RoomsTypes.CLASSROOM
    capacity: int | None = Field(default=None, ge=1)
    description: str | None = None
    floor : SimpleFloorSectionSchema

class RoomFilter(PaginationSchema):
    pass

class RoomStatusQuantity(BaseModel):
    Free : int
    Used : int
    Inaccessible : int