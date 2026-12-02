from sys import exc_info
from traceback import extract_tb

from fastapi import Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
from structlog import get_logger

from api.core.error_extract import _extract_postgres_error, _extract_sqlite_error

logger = get_logger()


async def global_integrity_error_handler(request: Request, exc: IntegrityError):
    orig = exc.orig
    
    if not isinstance(orig,Exception):
        raise Exception("Unknown Erro")
        
    parsed = _extract_postgres_error(orig) or _extract_sqlite_error(orig)

    if parsed:
        status_code, message = parsed
    else:
        status_code = status.HTTP_400_BAD_REQUEST
        message = "Erro de integridade nos dados enviados."
    
    
    
    return JSONResponse(
        status_code=status_code,
        content={"detail": message},
    )
    
async def unknown_error_handler(request : Request , exc : Exception):
    
    exc_type, exc_value, exc_tb = exc_info()
    last_frame = extract_tb(exc_tb)[-1]
    file = last_frame.filename
    module = file.split("/")[-1]
    
    logger.error(
        "Unknown Error",
        method=request.method,
        url=request.url.path,
        message=exc_value,
        module=module,
        file=file
    )
    
    return JSONResponse(
        status_code=500,
        content={
            "detail" : "An unknown error occurred"
        }
    )