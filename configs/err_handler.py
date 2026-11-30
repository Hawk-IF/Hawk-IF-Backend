from fastapi import Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from api.core.error_extract import _extract_postgres_error, _extract_sqlite_error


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