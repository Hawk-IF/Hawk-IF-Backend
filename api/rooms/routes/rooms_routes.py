from json import loads
from time import sleep
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, Response, status
from fastapi.sse import EventSourceResponse
from sqlmodel import Session

from api.account.decorators import require_groups
from api.account.deps import user_dep
from api.account.groups import SystemGroups
from api.account.models import User
from api.core.deps import event_bus_dep
from api.core.event_bus import (
    DeferredEventPublisher,
    EventChannels,
    publish_events_after_success,
)
from api.core.utils import valid_updated_data
from api.organization.deps import floor_repository_dep
from api.rooms.deps import room_repository_dep
from api.rooms.models import Room
from api.rooms.repositories import RoomRepository
from api.rooms.schemas import (
    RoomCreate,
    RoomDetail,
    RoomFilter,
    RoomRead,
    RoomStatusQuantity,
    RoomUpdate,
)
from api.rooms.services import update_room_status
from api.rooms.validations import validate_room_creation, validate_update_room
from configs.database import engine

router = APIRouter(tags=["Rooms"])


def get_deferred_event_publisher(event_bus: event_bus_dep) -> DeferredEventPublisher:
    return DeferredEventPublisher(event_bus)


@router.post(
    "/rooms/",
    response_model=RoomRead,
    status_code=status.HTTP_201_CREATED
)
@publish_events_after_success
async def create_room(
    data: RoomCreate,
    repository: room_repository_dep,
    floor_repository : floor_repository_dep,
    event_publisher: DeferredEventPublisher = Depends(get_deferred_event_publisher),
    user : User = Depends(require_groups(SystemGroups.COADS_GROUP)),
):
    validate_room_creation(data,user,floor_repository)
    result  = repository.create(Room(**data.model_dump()))
    update_room_status(repository, user.campus_id, event_publisher)
    return result

@router.get("/rooms/", response_model=list[RoomRead])
def get_rooms(
    repository: room_repository_dep,
    user : user_dep,
    filters: RoomFilter = Query(),
) -> list[RoomRead]:
    filters_selected = filters.model_dump(exclude_unset=True) 
    return repository.get_all(
        **filters_selected,
        campus_id=user.campus_id,
    )

@router.get(
    "/rooms/status-quantity/",
    response_class=EventSourceResponse,
    response_model=RoomStatusQuantity
)
async def get_quantity_rooms_by_status(
    user: user_dep,
    event_bus: event_bus_dep
):
    sub = await event_bus.subscribe(EventChannels.ROOM_STATUS_UPDATED)
    session = Session(engine)
    repository = RoomRepository(session)
    data = dict(repository.get_quantity_by_status(user.campus_id))
    session.close()
    
    yield data
    
    async for message in sub.listen():
        if message and message.get("type") == "message":
            message_data = loads(message.get("data"))
            if message_data.get("campus_id") == user.campus_id.__str__():
                yield message_data.get("status")

@router.get("/rooms/{room_id}/", response_model=RoomDetail)
def get_room(
    room_id: UUID,
    repository: room_repository_dep,
    user : user_dep
) -> RoomRead:
    return repository.get_by_id(room_id,user.campus_id)

@router.patch("/rooms/{room_id}/", response_model=RoomRead)
def update_room(
    room_id: UUID,
    data: RoomUpdate,
    repository: room_repository_dep,
    floor_repository : floor_repository_dep,
    user : User = Depends(require_groups(SystemGroups.COADS_GROUP))
) -> RoomRead:
    room = repository.get_by_id(room_id , user.campus_id)
    not_null_data = valid_updated_data(data)
    validate_update_room(room.floor_id , not_null_data , user ,floor_repository)
    return repository.update_by_id(room_id , not_null_data)

@router.delete("/rooms/{room_id}/", status_code=status.HTTP_204_NO_CONTENT)
def delete_room(
    room_id: UUID,
    repository: room_repository_dep,
    user : User = Depends(require_groups(SystemGroups.COADS_GROUP))
) -> Response:
    repository.get_by_id(room_id,user.campus_id)
    repository.delete_by_id(room_id)
