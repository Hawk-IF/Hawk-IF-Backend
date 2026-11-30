import inspect
from functools import wraps
from typing import Literal

from fastapi import HTTPException, status

from configs.settings import settings


def get_environment_is_equal(environments : Literal["development", "production"]):
    return settings.ENVIRONMENT in environments

def allowed_environments(environments: Literal["development", "production"]):
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            if settings.ENVIRONMENT not in environments:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Recurso não disponível neste ambiente."
                )
            return await func(*args, **kwargs)

        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            if settings.ENVIRONMENT not in environments:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Recurso não disponível neste ambiente."
                )
            return func(*args, **kwargs)

        if inspect.iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper

    return decorator