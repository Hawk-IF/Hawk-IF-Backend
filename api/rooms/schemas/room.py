from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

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
    name : str 
    number: int
    status: RoomsStatus
    capacity: int | None
    floor : SimpleFloorSectionSchema

class RoomDetail(BaseSystemSchema):
    model_config = ConfigDict(from_attributes=True)
    
    name: str
    number: int
    status: RoomsStatus
    type: RoomsTypes
    capacity: int
    description: str | None = None
    floor : SimpleFloorSectionSchema

class RoomFilter(PaginationSchema):
    name : str | None = Field(default=None)
    status : list[RoomsStatus] = Field(default=[])
    floors : list[UUID] = Field(default=[])
    sections : list[UUID] = Field(default=[])

class RoomStatusQuantity(BaseModel):
    Free : int
    Used : int
    Inaccessible : int

class RoomStatusChange(BaseModel):
    device_id : str
    state : Literal["on","off"]
    observed_at : datetime

class SimpleRoomSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    number: int    