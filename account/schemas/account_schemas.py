from pydantic import BaseModel , EmailStr
from uuid import UUID
from datetime import datetime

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