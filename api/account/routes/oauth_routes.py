from authlib.integrations.starlette_client import OAuthError
from fastapi import HTTPException, Response
from fastapi.requests import Request
from fastapi.responses import RedirectResponse
from fastapi.routing import APIRouter

from api.account.deps import group_repository_dep, oauth_dep, user_repository_dep
from api.account.security import create_access_token, create_refresh_token, set_tokens
from api.account.services import get_suap_user, sync_user_data
from api.organization.deps import campus_repository_dep, institution_repository_dep

router = APIRouter(
    tags=["oAuth"],
    prefix="/account"
)

@router.get("/suap/login/")
async def start_login_suap(request : Request , oauth : oauth_dep):
    callback_url = request.url_for("suap_callback")
    next_url = request.headers.get("origin") or "/"
    request.session["frontend_origin"] = next_url
    return await oauth.suap.authorize_redirect(request,callback_url)
    
@router.get(
    "/suap/login/callback",
    name="suap_callback",
    status_code=301
)
async def login_suap(
    request : Request , 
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
    
    frontend_origin = request.session.pop("frontend_origin", "/")
    response = RedirectResponse(frontend_origin,status_code=302)
    set_tokens(
        response,
        access_token,
        refresh_token
    )
    
    
    return response