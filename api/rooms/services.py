from json import dumps
from uuid import UUID

from api.core.event_bus import DeferredEventPublisher, EventChannels
from api.rooms.repositories import RoomRepository


def update_room_status(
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