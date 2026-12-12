from authlib.integrations.starlette_client import OAuthError
from fastapi import HTTPException, Response
from fastapi.requests import Request
from fastapi.routing import APIRouter

from api.account.deps import group_repository_dep, oauth_dep, user_repository_dep
from api.account.schemas.suap_schemas import SuapUser
from api.account.schemas.user_schemas import SimpleUserInfos
from api.account.security import create_access_token, create_refresh_token, set_tokens
from api.account.services import get_suap_user, sync_user_data
from api.organization.deps import campus_repository_dep, institution_repository_dep

router = APIRouter(
    tags=["oAuth"],
    prefix="/account"
)

@router.get("/suap/login/")
async def start_login_suap(request : Request , oauth : oauth_dep):
    return await oauth.suap.authorize_redirect(request,"http://localhost:8000/account/suap/login/callback")
    
@router.get(
    "/suap/login/callback",
    response_model=SimpleUserInfos
)
async def login_suap(
    request : Request , 
    response : Response,
    oauth : oauth_dep,
    repository : user_repository_dep,
    institution_repository : institution_repository_dep,
    campus_repository : campus_repository_dep
):
    try:
        token = await oauth.suap.authorize_access_token(request)
    except OAuthError as exc:
        raise HTTPException(status_code=400, detail=f"Falha na autenticação: {exc.error}")
    
    suap_user = await get_suap_user(oauth , token)
    
    user = sync_user_data(
        repository,
        institution_repository,
        campus_repository,
        suap_user
    )
    
    access_token = create_access_token(user)
    refresh_token = create_refresh_token(user)
    
    set_tokens(
        response,
        access_token,
        refresh_token
    )
    
    
    return user