from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr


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