from typing import Annotated

from fastapi import Depends

from configs.database import session_dep
from api.organization.repositories import (
    CampusRepository,
    FloorRepository,
    InstitutionRepository,
    SectionRepository,
)


def institution_repository_factory(session: session_dep) -> InstitutionRepository:
    return InstitutionRepository(session)


def campus_repository_factory(session: session_dep) -> CampusRepository:
    return CampusRepository(session)


def section_repository_factory(session: session_dep) -> SectionRepository:
    return SectionRepository(session)


def floor_repository_factory(session: session_dep) -> FloorRepository:
    return FloorRepository(session)


institution_repository_dep = Annotated[
    InstitutionRepository, Depends(institution_repository_factory)
]
campus_repository_dep = Annotated[CampusRepository, Depends(campus_repository_factory)]
section_repository_dep = Annotated[
    SectionRepository, Depends(section_repository_factory)
]
floor_repository_dep = Annotated[FloorRepository, Depends(floor_repository_factory)]
