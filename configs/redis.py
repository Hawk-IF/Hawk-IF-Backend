import logging
from typing import Annotated

from fastapi import Depends
from redis.asyncio import Redis

from configs.settings import settings

logger = logging.getLogger(__name__)


class RedisClient:
    def __init__(self , connection_url: str = settings.REDIS_URL):
        self.connection_url = connection_url
        self._client : Redis | None = None
        
    @property
    def client(self) -> Redis:
        if self._client is None:
            raise ValueError("Redis client is not connected. Call 'connect()' first.")
        return self._client
        
    def connect(self):
        self._client = Redis.from_url(self.connection_url,decode_responses=True)
        logger.info("redis connect")
        
    async def close(self):
        if self._client is not None:
            await self._client.close()
            self._client = None
        
async def get_redis_client():
    redis = RedisClient(settings.REDIS_URL)
    try:
        redis.connect()
        yield redis
    except Exception:
        logger.exception("Erro ao obter cliente Redis")
        raise
    finally:
        await redis.close()
        
redis_dep = Annotated[RedisClient, Depends(get_redis_client)]