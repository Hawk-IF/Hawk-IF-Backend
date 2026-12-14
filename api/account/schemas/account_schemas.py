from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field

from api.core.constants import REGISTRATION_CHAR_SIZE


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
    email : EmailStr | None = Field(default=None)
    registration : str | None = Field(default=None , max_length=REGISTRATION_CHAR_SIZE)
    password : str