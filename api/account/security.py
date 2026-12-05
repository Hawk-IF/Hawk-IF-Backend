from datetime import datetime, timedelta, timedelta, timezone
from typing import Literal

from fastapi import Response
from fastapi.exceptions import HTTPException
from fastapi.security.oauth2 import OAuth2PasswordBearer
from jwt import InvalidTokenError, decode, encode
from pwdlib.hashers.base import HasherProtocol
from pwdlib.hashers.bcrypt import BcryptHasher

from api.account.models import User
from api.account.repositories import UserRepository
from api.account.schemas.account_schemas import TokenData
from api.core.environments import get_environment_is_equal
from configs.settings import settings

system_password_hash = BcryptHasher()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="account/login/")

credentials_exception = HTTPException(
    status_code=401,
    detail="Could not validate credentials",
    headers={"WWW-Authenticate": "Bearer"},
)

def verify_password(password, hashed_password , password_hash : HasherProtocol):
    return password_hash.verify(password, hashed_password)

def get_password_hash(password , password_hash : HasherProtocol):
    return password_hash.hash(password)

def authenticate_user(email : str , password : str , repository : UserRepository , password_hash : HasherProtocol) -> User:
    error_exception = HTTPException(
            status_code=401,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = repository.get_by_email(email)
    if user is None:
        raise error_exception

    if not verify_password(password , user.password , password_hash):
        raise error_exception
    
    return user

def create_access_token(user: User):
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    iat = datetime.now(timezone.utc)
    data = {"sub" : str(user.id), "name" : user.name , "iat" : iat , "exp" : expire}
    encoded_jwt = encode(data, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return encoded_jwt

def create_refresh_token(user: User):
    expire = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    iat = datetime.now(timezone.utc)
    data = {"sub" : str(user.id), "iat" : iat , "exp" : expire , "type" : "refresh"}
    encoded_jwt = encode(data, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return encoded_jwt

def valid_token(token):
    try:
        return decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
    except InvalidTokenError:
        raise credentials_exception

def verify_token(token) -> TokenData:
    payload = valid_token(token)
    user_id = payload.get("sub")
    
    if user_id is None:
        raise credentials_exception
    
    return TokenData(**payload)
    
def get_access_token_by_refresh(refresh_token : str , repository : UserRepository):
    payload = valid_token(refresh_token)
    sub = payload.get("sub")
    if payload.get("type") != "refresh":
        raise credentials_exception
    
    return create_access_token(repository.get_by_id(sub))

def get_current_user(token: str, repository : UserRepository):
    data = verify_token(token)
    user = repository.get_by_id(data.sub)
    return user

def set_tokens(response : Response , access_token : str | None = None , refresh_token : str | None = None , same_site: Literal["none" , "lax"] = "lax"):
    is_production = get_environment_is_equal("production")
    
    if access_token:
        response.set_cookie(
            key="access_token",
            value=access_token,
            httponly=True,
            secure=is_production,
            samesite=same_site,
            max_age=int(timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES).total_seconds())
            )
        
    if refresh_token:
        response.set_cookie(
            key="refresh_token",
            value=refresh_token,
            httponly=True,
            secure=is_production,
            samesite=same_site,
            max_age=int(timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS).total_seconds()),
            path="/token/refresh"
            )
