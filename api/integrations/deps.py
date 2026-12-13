from fastapi import Depends
from typing import Annotated

from configs.database import session_dep

from api.integrations.security import api_key_header , get_client
from api.integrations.repositories import IntegrationRepository
from api.integrations.models import IntegrationClient

def integration_repository_factory(session : session_dep):
    return IntegrationRepository(session)

def integration_client_dep(repository : "integration_repository_dep" , token : "api_key_dep"):
    return get_client(repository , token)

integration_repository_dep = Annotated[IntegrationRepository , Depends(integration_repository_factory)]
api_key_dep = Annotated[str , Depends(api_key_header)]
api_client_dep = Annotated[IntegrationClient , Depends(integration_client_dep)]