from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from api.account.decorators import require_groups
from api.account.deps import user_dep
from api.account.groups import SystemGroups
from api.account.models import User
from api.core.schemas import ResponseListSchema
from api.rooms.deps import device_repository_dep, room_repository_dep
from api.rooms.filters import DevicesFilter
from api.rooms.models import Device
from api.rooms.schemas import (
    DeviceCreate,
    DeviceFilter,
    DeviceRead,
    DeviceUpdate,
)

router = APIRouter(tags=["Devices"])

@router.post(
    "/devices/",
    response_model=DeviceRead,
    status_code=status.HTTP_201_CREATED,
)
def create_device(
    data: DeviceCreate,
    repository: device_repository_dep,
    room_repository : room_repository_dep,
    user : User = Depends(require_groups(SystemGroups.COADS_GROUP))
) -> DeviceRead:

    if data.room_id is not None:
        room_repository.get_by_id(data.room_id, user.campus_id)
    
    device = Device(**data.model_dump(), campus_id=user.campus_id,)
    return repository.create(device)


@router.get("/devices/", response_model=ResponseListSchema[DeviceRead])
def get_devices(
    repository: device_repository_dep,
    user: User = Depends(require_groups(SystemGroups.COADS_GROUP)),
    filters: DeviceFilter = Query(),
):
    filters_selected = filters.model_dump(exclude_unset=True)

    filterset = DevicesFilter(repository)

    return filterset.filter(
        **filters_selected,
        campus_id=user.campus_id,
    )


@router.get("/devices/{device_id}/", response_model=DeviceRead)
def get_device(
    device_id: UUID,
    repository: device_repository_dep,
    user: User = Depends(require_groups(SystemGroups.COADS_GROUP)),
) -> DeviceRead:
    
    return repository.get_by_id(device_id, user.campus_id)


@router.patch("/devices/{device_id}/", response_model=DeviceRead)
def update_device(
    device_id: UUID,
    data: DeviceUpdate,
    repository: device_repository_dep,
    room_repository: room_repository_dep,
    user : User = Depends(require_groups(SystemGroups.COADS_GROUP))
) -> DeviceRead:

    repository.get_by_id(device_id, user.campus_id)

    if data.room_id is not None:
        room_repository.get_by_id(data.room_id, user.campus_id)

    updated_data = data.model_dump(exclude_unset=True)

    return repository.update_by_id(device_id, updated_data)


@router.delete("/devices/{device_id}/", status_code=status.HTTP_204_NO_CONTENT)
def delete_device(
    device_id: UUID,
    repository: device_repository_dep,
    user: User = Depends(require_groups(SystemGroups.COADS_GROUP))
) -> Response:
    repository.get_by_id(device_id, user.campus_id)
    repository.delete_by_id(device_id)

    return Response(status_code=status.HTTP_204_NO_CONTENT)
