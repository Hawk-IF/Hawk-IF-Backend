from typing import Annotated

from fastapi import Depends

from api.core.event_bus import EventBus
from configs.redis import RedisClient, redis_dep


def get_event_bus(redis_client: redis_dep) -> EventBus:
    return EventBus(redis_client)

event_bus_dep = Annotated[EventBus, Depends(get_event_bus)]