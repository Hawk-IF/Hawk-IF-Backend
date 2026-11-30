from uuid import UUID

from pydantic import BaseModel

from api.rooms.schemas.room import RoomStatusQuantity


class UpdateRoomStatusSchema(BaseModel):
    campus_id : UUID
    data : RoomStatusQuantity