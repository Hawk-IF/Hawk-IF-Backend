from fastapi import Depends , Request
from typing import Annotated

from configs.database import session_dep

from api.account.repositories import UserRepository , GroupRepository
from api.account.models import User
from api.account.security import get_current_user

def user_repository_factory(session : session_dep) -> UserRepository:
    return UserRepository(session)

def group_repository_factory(session : session_dep) -> GroupRepository:
    return GroupRepository(session)

def get_current_user_factory(repository : "user_repository_dep" , request :  Request):
    token = request.cookies.get("access_token")
    return get_current_user(token , repository)

user_repository_dep = Annotated[UserRepository , Depends(user_repository_factory)]
group_repository_dep = Annotated[GroupRepository , Depends(group_repository_factory)]
user_dep = Annotated[User , Depends(get_current_user_factory)]