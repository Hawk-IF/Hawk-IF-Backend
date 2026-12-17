from typing import Literal

from api.rooms.models import RoomsStatus


def get_room_status_by_device_state(state : Literal["on","off"]):
    room_status = RoomsStatus.USED
    if state == "off" : 
        room_status = RoomsStatus.FREE
    
    return room_status