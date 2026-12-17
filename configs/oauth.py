from typing import Annotated

from authlib.integrations.starlette_client import OAuth
from fastapi import Depends

from api.core.constants import SUAP_ACCESS_TOKEN_URL, SUAP_BASE_URL, SUAP_LOGIN_URL
from configs.settings import settings

oauth = OAuth()

oauth.register(
    name="suap",
    client_id=settings.SUAP_CLIENT_ID,
    client_secret=settings.SUAP_CLIENT_SECRET,
    authorize_url=SUAP_LOGIN_URL,
    code_challenge_method="S256",
    response_type="code",
    access_token_url=SUAP_ACCESS_TOKEN_URL,
    api_base_url=SUAP_BASE_URL,
)


oauth_dep = Annotated[OAuth , Depends(lambda:oauth)]