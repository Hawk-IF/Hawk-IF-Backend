from fastapi import HTTPException, Response

from api.account.models import User
from api.account.security import (
    create_access_token,
    create_refresh_token,
    set_tokens,
    system_password_hash,
    verify_password,
)


def user_is_create_with_suap(user : User):
    if user.password is None:
        raise HTTPException(
            400,
            detail="User account is created with suap"
        )
        
def valid_password(password , hash_password , error_message):
    is_correct_pass = verify_password(password,hash_password,system_password_hash)
    
    if not is_correct_pass:
        raise HTTPException(
            status_code=400,
            detail=error_message
        )
        
def set_user_tokens(user : User , response  : Response):
    access_token = create_access_token(user)
    refresh_token = create_refresh_token(user)
    set_tokens(
        response,access_token,refresh_token
    )