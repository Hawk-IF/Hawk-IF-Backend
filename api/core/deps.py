from fastapi import Depends
from typing import Annotated

from configs.redis import redis_dep , RedisClient
from api.core.event_bus import EventBus

def get_event_bus(redis_client: redis_dep) -> EventBus:
    return EventBus(redis_client)

event_bus_dep = Annotated[EventBus, Depends(get_event_bus)]