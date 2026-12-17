from uuid import UUID

from pydantic import BaseModel, Field

from api.core.constants import IP_SIZE, MASK_SIZE, MEDIUM_CHAR_SIZE
from api.core.schemas import BaseSystemSchema, PaginationSchema
from api.organization.schemas.campus import SimpleCampusSchema
from api.rooms.enums import DevicesTypes
from api.rooms.schemas.room import SimpleRoomSchema


class DeviceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=MEDIUM_CHAR_SIZE)
    ip: str = Field(min_length=1, max_length=IP_SIZE)
    mask: str = Field(min_length=1, max_length=MASK_SIZE)
    type: DevicesTypes = DevicesTypes.SENSORS
    room_id: UUID | None = None


class DeviceUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=MEDIUM_CHAR_SIZE)
    ip: str | None = Field(default=None, min_length=1, max_length=IP_SIZE)
    mask: str | None = Field(default=None, min_length=1, max_length=MASK_SIZE)
    type: DevicesTypes | None = None
    room_id: UUID | None = None


class DeviceRead(BaseSystemSchema):
    name: str
    ip: str
    mask: str
    type: DevicesTypes
    room: SimpleRoomSchema | None
    campus: SimpleCampusSchema

class DeviceFilter(PaginationSchema):
    name: str | None = None
    ip: str | None = None
    mask: str | None = None
    room_id: UUID | None = None
    type: list[DevicesTypes] | None = None
