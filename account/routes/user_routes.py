from fastapi.routing import APIRouter

from account.schemas.user_schemas import GroupSchema , UserDetailsSchema
from account.deps import user_dep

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
