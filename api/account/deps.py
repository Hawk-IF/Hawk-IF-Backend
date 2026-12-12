from typing import Annotated
from uuid import uuid4

from authlib.integrations.starlette_client import OAuth
from fastapi import Depends, Request

from api.account.models import User
from api.account.repositories import GroupRepository, UserRepository
from api.account.security import get_current_user
from api.core.constants import SUAP_ACCESS_TOKEN_URL, SUAP_BASE_URL, SUAP_LOGIN_URL
from configs.database import session_dep
from configs.settings import settings


def user_repository_factory(session : session_dep) -> UserRepository:
    return UserRepository(session)

def group_repository_factory(session : session_dep) -> GroupRepository:
    return GroupRepository(session)

def get_current_user_factory(repository : "user_repository_dep" , request :  Request):
    token = request.cookies.get("access_token")
    return get_current_user(token , repository)

def oauth_factory():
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
    
    return oauth

user_repository_dep = Annotated[UserRepository , Depends(user_repository_factory)]
group_repository_dep = Annotated[GroupRepository , Depends(group_repository_factory)]
user_dep = Annotated[User , Depends(get_current_user_factory)]

oauth_dep = Annotated[OAuth , Depends(oauth_factory)]