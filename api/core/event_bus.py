from enum import Enum
from functools import wraps
from inspect import signature
from typing import Awaitable, Callable, ParamSpec, TypeVar

from configs.redis import RedisClient

P = ParamSpec("P")
R = TypeVar("R")


class EventChannels(Enum):
    ROOM_STATUS_UPDATED = "room:status:updated"
    ROOM_UPDATED = "room:updated"
    

class EventBus:
    def __init__(self, redis_client: RedisClient):
        self.redis_client = redis_client

    async def publish(self, channel: EventChannels, message: str):
        await self.redis_client.client.publish(channel.value, message)

    async def subscribe(self, channel: EventChannels):
        pubsub = self.redis_client.client.pubsub()
        await pubsub.subscribe(channel.value)
        return pubsub


class DeferredEventPublisher:
    def __init__(self, event_bus: EventBus) -> None:
        self.event_bus = event_bus
        self._pending_events: list[tuple[EventChannels, str]] = []

    def add_event(self, channel: EventChannels, message: str) -> None:
        self._pending_events.append((channel, message))

    async def publish_pending(self) -> None:
        pending_events = self._pending_events
        self._pending_events = []
        for channel, message in pending_events:
            await self.event_bus.publish(channel, message)

    def discard_pending(self) -> None:
        self._pending_events.clear()


def publish_events_after_success(
    view: Callable[P, Awaitable[R]],
) -> Callable[P, Awaitable[R]]:
    """Publish queued events when the decorated async function succeeds."""
    view_signature = signature(view)
    if "event_publisher" not in view_signature.parameters:
        raise TypeError(
            "Decorated functions must declare an 'event_publisher' parameter."
        )

    @wraps(view)
    async def wrapped(*args: P.args, **kwargs: P.kwargs) -> R:
        bound_arguments = view_signature.bind_partial(*args, **kwargs)
        event_publisher = bound_arguments.arguments.get("event_publisher")
        if not isinstance(event_publisher, DeferredEventPublisher):
            raise TypeError(
                "'event_publisher' must be a DeferredEventPublisher instance."
            )

        try:
            result = await view(*args, **kwargs)
        except BaseException:
            event_publisher.discard_pending()
            raise

        await event_publisher.publish_pending()
        return result

    return wrapped
    
            