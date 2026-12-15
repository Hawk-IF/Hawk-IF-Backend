from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from api.account.decorators import require_groups
from api.account.deps import user_dep
from api.account.groups import SystemGroups
from api.account.models import User
from api.core.schemas import ResponseListSchema
from api.core.utils import valid_updated_data
from api.organization.deps import section_repository_dep
from api.organization.filters import SectionsFilter
from api.organization.models import Section
from api.organization.schemas import (
    SectionCreate,
    SectionFilter,
    SectionRead,
    SectionUpdate,
)

router = APIRouter(tags=["Sections"])


@router.post(
    "/sections/",
    response_model=SectionRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[
        Depends(require_groups(SystemGroups.COADS_GROUP))
    ]
)
def create_section(
    data: SectionCreate,
    repository: section_repository_dep,
    user : user_dep, 
) -> Section:
    return repository.create(Section(**data.model_dump(),campus_id=user.campus_id))


@router.get(
    "/sections/", 
    response_model=ResponseListSchema[SectionRead]
)
def get_sections(
    repository: section_repository_dep,
    user: user_dep,
    filters: SectionFilter = Query(),
):
    filter_select = filters.model_dump(exclude_unset=True)
    filterset = SectionsFilter(repository)

    return filterset.filter(
        **filter_select,
        campus_id=user.campus_id,
    )


@router.get("/sections/{section_id}/", response_model=SectionRead)
def get_section(
    section_id: UUID, 
    repository: section_repository_dep,
    user : user_dep
) -> Section:
    return repository.get_or_404(id=section_id,campus_id=user.campus_id)


@router.patch(
    "/sections/{section_id}/", 
    response_model=SectionRead,
    dependencies=[Depends(require_groups(SystemGroups.COADS_GROUP))]
)
def update_section(
    section_id: UUID, 
    data: SectionUpdate, 
    repository: section_repository_dep,
) -> Section:
    repository.get_by_id(section_id)
    not_none_data = valid_updated_data(data)
    return repository.update_by_id(section_id, not_none_data)


@router.delete("/sections/{section_id}/", status_code=status.HTTP_204_NO_CONTENT)
def delete_section(
    section_id: UUID, 
    repository: section_repository_dep,
    user : User = Depends(require_groups(SystemGroups.COADS_GROUP))
) -> Response:
    section = repository.get_by_id(section_id)
    
    if not user.campus_id == section.campus_id:
        raise HTTPException(
            403,
            "You can't delete this section"
        )
    
    repository.delete_by_id(section_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
