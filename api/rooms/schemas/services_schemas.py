from pydantic import BaseModel
from uuid import UUID

from api.rooms.schemas.room import RoomStatusQuantity

class UpdateRoomStatusSchema(BaseModel):
    campus_id : UUID
    data : RoomStatusQuantity