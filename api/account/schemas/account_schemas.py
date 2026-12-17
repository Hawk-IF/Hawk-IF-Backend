from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr

from api.account.schemas.schemas_types import RegistrationStr


class TokenPair(BaseModel):
    access_token: str
    refresh_token : str

class TokenData(BaseModel):
    sub : UUID
    name : str
    iat : datetime
    exp : datetime
    
class LoginAnyUser(BaseModel):
    email : EmailStr
    
class LoginUser(BaseModel):
    identify : RegistrationStr | EmailStr
    password : str