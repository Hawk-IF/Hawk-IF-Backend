from typing import Annotated
from fastapi import Depends
from authlib.integrations.starlette_client import OAuth


from configs.settings import settings

from api.core.constants import SUAP_ACCESS_TOKEN_URL, SUAP_BASE_URL, SUAP_LOGIN_URL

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