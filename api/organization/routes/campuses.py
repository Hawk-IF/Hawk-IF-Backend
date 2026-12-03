from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from api.account.decorators import require_groups
from api.account.groups import SystemGroups
from api.core.schemas import ResponseListSchema
from api.core.utils import valid_updated_data
from api.organization.deps import campus_repository_dep
from api.organization.models import Campus
from api.organization.schemas import (
    CampusCreate,
    CampusFilter,
    CampusRead,
    CampusUpdate,
)

router = APIRouter(tags=["Campuses"])


@router.post(
    "/campuses/",
    response_model=CampusRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[
        Depends(require_groups(SystemGroups.INSTITUTION_COORDINATOR))
    ]
)
def create_campus(data: CampusCreate, repository: campus_repository_dep) -> Campus:
    return repository.create(Campus(**data.model_dump()))

@router.get(
    "/campuses/",
    response_model=ResponseListSchema[CampusRead],
)
def get_campuses(repository: campus_repository_dep , filters : CampusFilter = Query()) -> list[Campus]:
    filter_select = filters.model_dump(exclude_unset=True)
    
    data = repository.get_all(
        **filter_select,
    )
    
    total = 0
    
    if filters.institution_id:
        total = repository.count(institution_id = filters.institution_id)
    else:
        total = repository.count()
    return ResponseListSchema(total=total,data=data)

@router.get(
    "/campuses/{campus_id}/", 
    response_model=CampusRead
)
def get_campus(campus_id: UUID, repository: campus_repository_dep) -> Campus:
    return repository.get_by_id(campus_id)

@router.patch(
    "/campuses/{campus_id}/", 
    response_model=CampusRead,
        dependencies=[
        Depends(require_groups(SystemGroups.INSTITUTION_COORDINATOR))
    ]
)
def update_campus(
    campus_id: UUID, data: CampusUpdate, repository: campus_repository_dep
) -> Campus:
    repository.get_by_id(campus_id)
    not_none_data = valid_updated_data(data)
    return repository.update_by_id(campus_id, not_none_data)

@router.delete(
    "/campuses/{campus_id}/",
    status_code=status.HTTP_204_NO_CONTENT,
        dependencies=[
        Depends(require_groups(SystemGroups.INSTITUTION_COORDINATOR))
    ]
)
def delete_campus(campus_id: UUID, repository: campus_repository_dep) -> Response:
    repository.get_by_id(campus_id)
    repository.delete_by_id(campus_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
