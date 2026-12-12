from json import dumps
from uuid import UUID

from api.core.event_bus import DeferredEventPublisher, EventChannels
from api.rooms.models import Room
from api.rooms.repositories import RoomRepository
from api.rooms.schemas.room import RoomDetail


def sent_update_room_status(
    repository: RoomRepository,
    campus_id: UUID,
    event_publisher: DeferredEventPublisher,
) -> None:
    status_data = dict(repository.get_quantity_by_status(campus_id))
    final_data = {"status": status_data, "campus_id": str(campus_id)}
    event_publisher.add_event(
        EventChannels.ROOM_STATUS_UPDATED,
        dumps(final_data)
    )

def sent_update_room(
    room : Room,
    event_publisher: DeferredEventPublisher,
):
    data = {
        "room_id" : str(room.id) , "room" : RoomDetail.model_validate(room).model_dump(mode="json")
    }    
    
    event_publisher.add_event(
        EventChannels.ROOM_UPDATED,
        dumps(data)
    )
    
def send_update_room_event_service(
    repository: RoomRepository,
    campus_id: UUID,
    room : Room,
    event_publisher: DeferredEventPublisher,
):
    sent_update_room_status(repository , campus_id , event_publisher)
    sent_update_room(room , event_publisher)

def send_create_room_event_service(
    repository: RoomRepository,
    campus_id: UUID,
    event_publisher: DeferredEventPublisher,
):
    
    sent_update_room_status(repository , campus_id , event_publisher)
    
def sent_delete_room_event_service(
    repository: RoomRepository,
    campus_id: UUID,
    event_publisher: DeferredEventPublisher,
):
    sent_update_room_status(repository , campus_id , event_publisher)
    