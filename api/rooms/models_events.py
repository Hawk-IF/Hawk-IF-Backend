from enum import Enum

from sqlalchemy import event

from api.rooms.models import Room


@event.listens_for(Room, "before_insert")
@event.listens_for(Room, "before_update")
def generate_room_name(mapper, connection, target: Room):
    if target.name is None:
        room_type = target.type.value if isinstance(target.type, Enum) else target.type
        target.name = f"{room_type} {target.number}"