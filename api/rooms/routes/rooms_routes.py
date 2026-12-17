from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from fastapi.sse import EventSourceResponse
from sqlmodel import Session

from api.account.decorators import require_groups
from api.account.deps import user_dep
from api.account.groups import SystemGroups
from api.account.models import User
from api.core.deps import deferred_event_publish, event_bus_dep
from api.core.event_bus import (
    EventChannels,
    publish_events_after_success,
)
from api.core.schemas import ResponseListSchema
from api.core.utils import get_event_data, valid_updated_data
from api.integrations.deps import api_client_dep
from api.organization.deps import floor_repository_dep
from api.rooms.deps import device_repository_dep, room_repository_dep
from api.rooms.filters import RoomsFilter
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
from api.rooms.schemas.room import RoomStatusChange
from api.rooms.services import (
    send_create_room_event_service,
    send_update_room_event_service,
    sent_delete_room_event_service,
)
from api.rooms.utils import get_room_status_by_device_state
from api.rooms.validations import validate_room_creation, validate_update_room
from configs.database import engine

router = APIRouter(tags=["Rooms"])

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
    event_publisher: deferred_event_publish,
    user : User = Depends(require_groups(SystemGroups.COADS_GROUP)),
):
    validate_room_creation(data,user,floor_repository)
    result  = repository.create(Room(**data.model_dump()))
    send_create_room_event_service(repository, user.campus_id, event_publisher)
    return result

@router.get("/rooms/", response_model=ResponseListSchema[RoomRead])
def get_rooms(
    repository: room_repository_dep,
    user : user_dep,
    filters: RoomFilter = Query(),
):
    filters_selected = filters.model_dump(exclude_unset=True) 
    filterset = RoomsFilter(repository)
    return filterset.filter(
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
        message_data = get_event_data(message)
        if message_data and message_data.get("campus_id") == user.campus_id.__str__():
            yield message_data.get("status")

@router.get(
    "/rooms/{room_id}/", 
    response_model=RoomDetail,
    response_class=EventSourceResponse,
)
async def get_room(
    room_id: UUID,
    user : user_dep,
    event_bus : event_bus_dep
):
    session = Session(engine)
    repository = RoomRepository(session) 
    room = repository.get_by_id(room_id,user.campus_id)
    data = RoomDetail.model_validate(room)
    
    session.close()
    
    yield data
    
    sub = await event_bus.subscribe(EventChannels.ROOM_UPDATED)
    
    async for message in sub.listen():
        message_data = get_event_data(message)
        if message_data and message_data.get("room_id") == room_id.__str__():
            yield message_data.get("room")
    
    

@router.patch("/rooms/{room_id}/", response_model=RoomRead)
@publish_events_after_success
async def update_room(
    room_id: UUID,
    data: RoomUpdate,
    repository: room_repository_dep,
    floor_repository : floor_repository_dep,
    event_publisher: deferred_event_publish,
    user : User = Depends(require_groups(SystemGroups.COADS_GROUP))
) -> RoomRead:
    room = repository.get_by_id(room_id , user.campus_id)
    not_null_data = valid_updated_data(data)
    validate_update_room(room.floor_id , not_null_data , user ,floor_repository)
    update_room = repository.update_by_id(room_id , not_null_data)
    send_update_room_event_service(repository , user.campus_id , update_room , event_publisher)
    return update_room

@router.delete(
    "/rooms/{room_id}/", 
    status_code=status.HTTP_204_NO_CONTENT
)
@publish_events_after_success
async def delete_room(
    room_id: UUID,
    repository: room_repository_dep,
    event_publisher: deferred_event_publish,
    user : User = Depends(require_groups(SystemGroups.COADS_GROUP))
) -> Response:
    repository.get_by_id(room_id,user.campus_id)
    repository.delete_by_id(room_id)
    sent_delete_room_event_service(repository , user.campus_id , event_publisher)

@router.post("/rooms/status/")
@publish_events_after_success
async def set_room_status(
    data : RoomStatusChange,
    repository : device_repository_dep,
    room_repository : room_repository_dep,
    api_client : api_client_dep,
    event_publisher : deferred_event_publish
):
    device = repository.get_or_404(entity_id = data.device_id)
    
    if not device.campus_id == api_client.campus_id:
        raise HTTPException(
            403,
            detail="device is can't update a room from this campus"
        )
    
    room = device.room
    room.status = get_room_status_by_device_state(data.state)
    update_room = room_repository.update_by_id(room.id , room.model_dump())
    send_update_room_event_service(
        room_repository,
        api_client.campus_id,
        update_room,
        event_publisher
    )
    
    return "status update"
