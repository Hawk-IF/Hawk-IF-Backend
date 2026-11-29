from uuid import UUID

from fastapi import APIRouter, Query, Response, status , Depends

from api.rooms.deps import device_repository_dep
from api.rooms.schemas import (
    DeviceCreate,
    DeviceFilter,
    DeviceRead,
    DeviceUpdate,
)


from api.account.models import User
from api.account.decorators import require_groups
from api.account.groups import SystemGroups

from api.rooms.deps import room_repository_dep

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
    room_repository.get_by_id(data.room_id , user.campus_id)
    return repository.create(data)


@router.get("/devices/", response_model=list[DeviceRead])
def get_devices(
    repository: device_repository_dep,
    filters: DeviceFilter = Query(),
) -> list[DeviceRead]:
    raise NotImplementedError("Listagem de dispositivos ainda não implementada")


@router.get("/devices/{device_id}/", response_model=DeviceRead)
def get_device(
    device_id: UUID,
    repository: device_repository_dep,
) -> DeviceRead:
    raise NotImplementedError("Consulta de dispositivo ainda não implementada")


@router.patch("/devices/{device_id}/", response_model=DeviceRead)
def update_device(
    device_id: UUID,
    data: DeviceUpdate,
    repository: device_repository_dep,
    user : User = Depends(require_groups(SystemGroups.COADS_GROUP))
) -> DeviceRead:
    raise NotImplementedError("Atualização de dispositivo ainda não implementada")


@router.delete("/devices/{device_id}/", status_code=status.HTTP_204_NO_CONTENT)
def delete_device(
    device_id: UUID,
    repository: device_repository_dep,
    user : User = Depends(require_groups(SystemGroups.COADS_GROUP))
) -> Response:
    raise NotImplementedError("Exclusão de dispositivo ainda não implementada")
