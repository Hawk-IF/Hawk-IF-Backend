from fastapi.exceptions import HTTPException
from fastapi.security import APIKeyHeader

from api.integrations.repositories import IntegrationRepository

api_key_header = APIKeyHeader(name="X-API-KEY",auto_error=False)

def get_client(repository : IntegrationRepository , api_key : str):
    client = repository.get_first(
        api_key=api_key,
    )
    
    if client is None:
        raise HTTPException(status_code=404,detail="Client not found")
    
    if not client.is_active:
        raise HTTPException(status_code=401,detail="Invalid APi key")
    
    return client