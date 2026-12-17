
from api.core.filters import BaseFilter, EqualIdFilter, ILikeFilter, InListFilter
from api.organization.models import Floor, Section
from api.rooms.models import Room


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