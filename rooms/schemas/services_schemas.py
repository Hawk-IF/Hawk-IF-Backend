from pydantic import BaseModel
from uuid import UUID

from rooms.schemas.room import RoomStatusQuantity

class UpdateRoomStatusSchema(BaseModel):
    campus_id : UUID
    data : RoomStatusQuantity