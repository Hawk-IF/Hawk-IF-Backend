from fastapi import HTTPException, Request, Response
from fastapi.routing import APIRouter

from api.account.deps import user_dep, user_repository_dep
from api.account.schemas.account_schemas import LoginAnyUser, LoginUser
from api.account.schemas.user_schemas import SimpleUserInfos
from api.account.security import (
    create_access_token,
    create_refresh_token,
    get_access_token_by_refresh,
    set_tokens,
    verify_token,
)
from api.account.utils import set_user_tokens, user_is_create_with_suap, valid_password
from api.core.environments import allowed_environments, get_environment_is_equal

router = APIRouter(
    prefix="/token",
    tags=["Token"],
)

system_is_in_dev = get_environment_is_equal("development")

@router.post(
    "/verify/",
    status_code=204
)
def verify_access_token(request : Request , repository : user_repository_dep):
    token = request.cookies.get("access_token")
    data = verify_token(token)
    repository.get_by_id(data.sub)

@router.post(
    "/refresh/",
    status_code=204
)
def refresh_user_access_token(request : Request,response :Response , repository : user_repository_dep):
    refresh_token = request.cookies.get("refresh_token")
    access_token = get_access_token_by_refresh(refresh_token , repository)
    set_tokens(response,access_token=access_token)

@router.post(
    "/logout/",
    status_code=204,
)
def logout_user(response : Response , user : user_dep):
    response.delete_cookie(
        "access_token"
    )
    response.delete_cookie(
        "refresh_token",
        path="/token/refresh"
    )
    
@router.post(
    "/access/",
    response_model=SimpleUserInfos,
)
def login_user(
    response : Response,
    data : LoginUser,
    repository : user_repository_dep,  
):
    user = repository.get_all(email=data.identify,registration=data.identify)[0]
    error_message = "User identify or password is incorrect"
    
    if user is None:
        raise HTTPException(
            400,
            detail=error_message
        )
        
    user_is_create_with_suap(user)
    valid_password(data.password , user.password , error_message)
    set_user_tokens(user , response)
    
    return user

@router.post(
    "/login-any-user/",
    response_model=SimpleUserInfos,
    tags=["Development"],
    include_in_schema=system_is_in_dev,
)
@allowed_environments(["development"])
async def login_any_user(response : Response , data : LoginAnyUser , repository : user_repository_dep):
    """
        View Exclusiva do ambiente de desenvolvimento (ou seja no .env ENVIRONMENT deve estar igual a development )
        usada para realizar o login de forma simples em qualquer usuario , pois até o momento a autenticação é feita exclusivamente via suap, o que torna impossivel alguns testes / praticas
        
        # Args:
            email : email do user que voce deseja logar
        
        # Retorno:
            token pair: o access token e o refresh token
            
        **Atenção os tokens dessa view não são http only**
    """
    
    user = repository.get_by_email(data.email)
    access_token = create_access_token(user)
    refresh_token = create_refresh_token(user)
    set_tokens(
        response,access_token,refresh_token
    )
    return user