from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from api.account.decorators import require_groups
from api.account.deps import user_dep
from api.account.groups import SystemGroups
from api.account.models import User
from api.core.schemas import ResponseListSchema
from api.core.utils import valid_updated_data
from api.organization.deps import floor_repository_dep, section_repository_dep
from api.organization.filters import FloorFilterset
from api.organization.models import Floor, Section
from api.organization.schemas import FloorCreate, FloorFilter, FloorRead, FloorUpdate
from api.organization.validations import validate_floor_creation, validate_update_floor

router = APIRouter(tags=["Floors"])


@router.post(
    "/floors/",
    response_model=FloorRead,
    status_code=status.HTTP_201_CREATED,
)
def create_floor(data: FloorCreate, repository: floor_repository_dep , section_repository : section_repository_dep , user : User = Depends(require_groups(SystemGroups.COADS_GROUP))) -> Floor:
    validate_floor_creation(data,user,section_repository)
    return repository.create(Floor(**data.model_dump()))


@router.get("/floors/", response_model=ResponseListSchema[FloorRead])
def get_floors(repository: floor_repository_dep , user : user_dep ,filters : FloorFilter = Query()) -> list[Floor]:
    filter_select = filters.model_dump(exclude_unset=True)
    filterset = FloorFilterset(repository)
    result = filterset.filter(
        **filter_select,
        campus_id=user.campus_id
    )
    
    return result


@router.get(
    "/floors/{floor_id}/", 
    response_model=FloorRead
)
def get_floor(
    floor_id: UUID, 
    repository: floor_repository_dep,
    user : user_dep
) -> Floor:
    return repository.get_by_id(id=floor_id,campus_id=user.campus.id)
    

@router.patch("/floors/{floor_id}/", response_model=FloorRead)
def update_floor(
    floor_id: UUID, data: FloorUpdate, repository: floor_repository_dep , section_repository : section_repository_dep , user : User = Depends(require_groups(SystemGroups.COADS_GROUP))
) -> Floor:
    
    not_none_data = valid_updated_data(data)
    validate_update_floor(floor_id,data,user,repository , section_repository)
    return repository.update_by_id(floor_id, not_none_data)


@router.delete(
    "/floors/{floor_id}/", 
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_floor(
    floor_id: UUID, 
    repository: floor_repository_dep,
    user : User = Depends(require_groups(SystemGroups.COADS_GROUP))
) -> Response:
    repository.get_by_id(id=floor_id,campus_id=user.campus.id)
    repository.delete_by_id(floor_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
