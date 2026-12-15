from api.core.filters import BaseFilter , InListFilter , EqualIdFilter
from api.organization.models import Floor , Section

class FloorFilterset(BaseFilter):
    fields = {
        "sections" : InListFilter(
            Floor.section_id
        ),
        "campus_id" : EqualIdFilter(
            Section.campus_id
        )
    }