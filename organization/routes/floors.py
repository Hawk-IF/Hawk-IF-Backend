from uuid import UUID

from fastapi import APIRouter, Response, status , Query

from organization.deps import floor_repository_dep
from organization.models import Floor
from organization.schemas import FloorCreate, FloorRead, FloorUpdate , FloorFilter

from core.utils import valid_updated_data

router = APIRouter(tags=["Floors"])


@router.post(
    "/floors/",
    response_model=FloorRead,
    status_code=status.HTTP_201_CREATED,
)
def create_floor(data: FloorCreate, repository: floor_repository_dep) -> Floor:
    return repository.create(Floor(**data.model_dump()))


@router.get("/floors/", response_model=list[FloorRead])
def get_floors(repository: floor_repository_dep , filters : FloorFilter = Query()) -> list[Floor]:
    return repository.get_all(
        skip=filters.offset,
        limit=filters.limit
    )


@router.get("/floors/{floor_id}/", response_model=FloorRead)
def get_floor(floor_id: UUID, repository: floor_repository_dep) -> Floor:
    return repository.get_by_id(floor_id)


@router.patch("/floors/{floor_id}/", response_model=FloorRead)
def update_floor(
    floor_id: UUID, data: FloorUpdate, repository: floor_repository_dep
) -> Floor:
    not_none_data = valid_updated_data(data)
    return repository.update_by_id(floor_id, not_none_data)


@router.delete("/floors/{floor_id}/", status_code=status.HTTP_204_NO_CONTENT)
def delete_floor(floor_id: UUID, repository: floor_repository_dep) -> Response:
    repository.delete_by_id(floor_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
