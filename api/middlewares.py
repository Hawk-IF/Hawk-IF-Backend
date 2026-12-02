from datetime import datetime, timezone

from starlette.middleware.base import BaseHTTPMiddleware
from structlog import get_logger

logger = get_logger()

class LoggingMiddleware(
    BaseHTTPMiddleware
):

    async def dispatch(self, request, call_next):
        start_at = datetime.now(timezone.utc)
        response = await call_next(request)
        response_time = datetime.now(timezone.utc) - start_at
        minutes, seconds = divmod(response_time.total_seconds(), 60)
        
        client_ip = request.client.host if request.client else "unknown client"
        
        logger.info(
            "Request",
            method=request.method,
            url = request.url.path,
            status_code = response.status_code,
            response_time=f"Minutes: {minutes} , Seconds : {seconds} , Milliseconds: {response_time.microseconds} ",
            client_ip = client_ip
        )
        return response