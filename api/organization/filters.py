from api.core.filters import BaseFilter, EqualFilter, EqualIdFilter, ILikeFilter
from api.organization.models import Campus, Floor, Institution, Section


class CampusesFilter(BaseFilter[Campus]):
    fields = {
        "name": ILikeFilter(
            Campus.name
        ),
        "acronym": ILikeFilter(
            Campus.acronym
            ),
        "institution_id": EqualIdFilter(
            Campus.institution_id
            ),
    }

class FloorsFilter(BaseFilter[Floor]):
    fields = {
        "number": EqualFilter(
            Floor.number
            ),
        "section_id": EqualIdFilter(
            Floor.section_id
            ),
        "campus_id": EqualIdFilter(
            Section.campus_id
            ),
    }

class InstitutionsFilter(BaseFilter[Institution]):
    fields = {
        "name": ILikeFilter(Institution.name),
        "acronym": ILikeFilter(Institution.acronym),
    }

class SectionsFilter(BaseFilter[Section]):
    fields = {
        "name": ILikeFilter(Section.name),
        "campus_id": EqualIdFilter(Section.campus_id),
    }