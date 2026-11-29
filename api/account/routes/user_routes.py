from fastapi.routing import APIRouter
from fastapi import Response

from api.account.schemas.user_schemas import GroupSchema , UserDetailsSchema , RegisterUserSchema , SimpleUserInfos
from api.account.deps import user_dep , user_repository_dep  , group_repository_dep
from api.account.security import get_password_hash , system_password_hash
from api.account.models import User
from api.account.groups import SystemGroups
from api.account.security import set_tokens,create_access_token , create_refresh_token

router = APIRouter(
    prefix="/account",
    tags=["User"],
)

@router.get(
    "/me/groups/",
    response_model=list[GroupSchema]
)
def get_user_groups(user : user_dep):
    return user.groups

@router.get(
    "/me/",
    response_model=UserDetailsSchema
)
async def get_my_infos(user : user_dep):
    return user

@router.post(
    "/register/",
    response_model=SimpleUserInfos,
    status_code=201
)
def register_user(
    data : RegisterUserSchema,
    repository : user_repository_dep,
    group_repository : group_repository_dep,
    response : Response,
):
    data_dict = data.model_dump()
    password = get_password_hash(
        data_dict.pop("password"),
        system_password_hash
    )
    
    group = group_repository.get_first(
        name=SystemGroups.VISITOR.value
    )
    
    user = repository.create(
        User(
            **data_dict,
            password=password,
            groups=[group]
        )
    )
    
    access_token = create_access_token(user)
    refresh_token = create_refresh_token(user)
    set_tokens(response , access_token , refresh_token)
    return user