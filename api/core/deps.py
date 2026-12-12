from typing import Annotated

from fastapi import Depends

from api.core.event_bus import DeferredEventPublisher, EventBus
from configs.redis import redis_dep


def get_event_bus(redis_client: redis_dep) -> EventBus:
    return EventBus(redis_client)

def get_deferred_event_publisher(event_bus: "event_bus_dep") -> DeferredEventPublisher:
    return DeferredEventPublisher(event_bus)

event_bus_dep = Annotated[EventBus, Depends(get_event_bus)]
deferred_event_publish = Annotated[DeferredEventPublisher , Depends(get_deferred_event_publisher)]