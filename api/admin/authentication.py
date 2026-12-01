from jwt import decode
from jwt.exceptions import InvalidTokenError
from sqladmin.authentication import AuthenticationBackend
from sqlmodel import Session
from starlette.requests import Request
from starlette.responses import RedirectResponse

from api.account.repositories import UserRepository
from api.account.security import (
    authenticate_user,
    create_access_token,
    create_refresh_token,
    get_access_token_by_refresh,
    system_password_hash,
)
from configs.database import engine
from configs.settings import settings


class AdminAuth(AuthenticationBackend):
    def get_session(self):
        self._session = Session(engine)
        return self._session
    
    def close_session(self):
        self._session.close()
    
    def get_user_repository(self):
        session = self.get_session()
        repository = UserRepository(session)
        return repository
    
    def valid_token(self , token : str):
        try:
            return decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        except InvalidTokenError:
            return False
        
    def get_access_by_refresh_token(self,refresh_token , repository):
        payload = self.valid_token(refresh_token)
        if payload and payload.get("type") != "refresh":
            raise Exception("incorrect token")
            
        sub = payload.get("sub")
        return create_access_token(repository.get_by_id(sub))
    
    def authentication_user(self,username , password):
        repository = self.get_user_repository()
        try:
            user = authenticate_user(
                username,password,repository,system_password_hash
            )
        except Exception:
            return False
        finally:
            self.close_session()
        
        if not user.is_staff:
            return False 
        
        return user
        
    
    async def login(self, request: Request) -> bool | RedirectResponse:
        form = await request.form()
        username, password = form["username"], form["password"]
        user = self.authentication_user(username,password)
        
        if not user:
            return False
        
        access_token = create_access_token(user)
        refresh_token = create_refresh_token(user)
        
        request.session.update({"access_token": access_token})
        request.session.update({"refresh_token": refresh_token})

        return True

    async def logout(self, request: Request) -> bool | RedirectResponse:
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        access_token = request.session.get("access_token")
        refresh_token = request.session.get("refresh_token")
        repository = self.get_user_repository()
        
        data = self.valid_token(access_token)
        
        if not data:
            try:
                access_token = self.get_access_by_refresh_token(refresh_token,repository)
                data = self.valid_token(access_token)
                if not data:
                    return False
            except Exception:
                return False

        user = repository.get_by_id(data.get("sub"))
        if not user.is_staff:
            return False 

        return True
