
from api.core.filters import BaseFilter, EqualIdFilter, ILikeFilter, InListFilter
from api.organization.models import Floor, Section
from api.rooms.models import Device, Room


class RoomsFilter(BaseFilter):
    fields = {
        "name" : ILikeFilter(
            Room.name
        ),
        "campus_id" : EqualIdFilter(
            Section.campus_id
        ),
        "status" : InListFilter(
          Room.status  
        ),
        "floors" : InListFilter(
            Room.floor_id
        ),
        "sections" : InListFilter(
            Floor.section_id
        )
    }

class DevicesFilter(BaseFilter[Device]):
    fields = {
        "name": ILikeFilter(
            Device.name
        ),
        "ip": ILikeFilter(
            Device.ip
        ),
        "mask": ILikeFilter(
            Device.mask
        ),
        "campus_id": EqualIdFilter(
            Device.campus_id
        ),
        "room_id": EqualIdFilter(
            Device.room_id
        ),
        "type": InListFilter(
            Device.type
        ),
    } 
