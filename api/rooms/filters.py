
from api.rooms.models import Room
from api.organization.models import Section , Floor
from api.core.filters import BaseFilter , ILikeFilter , EqualIdFilter , InListFilter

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