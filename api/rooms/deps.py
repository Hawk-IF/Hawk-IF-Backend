from typing import Annotated

from fastapi import Depends

from configs.database import session_dep
from api.rooms.repositories import DeviceRepository, RoomRepository


def room_repository_factory(session: session_dep) -> RoomRepository:
    return RoomRepository(session)


def device_repository_factory(session: session_dep) -> DeviceRepository:
    return DeviceRepository(session)


room_repository_dep = Annotated[
    RoomRepository,
    Depends(room_repository_factory),
]
device_repository_dep = Annotated[
    DeviceRepository,
    Depends(device_repository_factory),
]
