from uuid import UUID

from pydantic import BaseModel, EmailStr, Field

from api.core.constants import LONG_CHAR_SIZE, MEDIUM_CHAR_SIZE
from api.core.schemas import BaseSystemSchema
from api.organization.schemas.campus import UserCampusSchema


class GroupSchema(BaseModel):
    name : str
     
class UserDetailsSchema(BaseSystemSchema):
    name : str = Field(
        examples=[
            "José Guilherme",
            "Pedro Henrique",
            "Pietro"
        ]
    )
    photo_url : None | str = Field(
        default=None,
    )
    registration : str | None
    email : EmailStr
    campus : UserCampusSchema
    
    groups : list[GroupSchema]
    
class RegisterUserSchema(
    BaseModel
):
    name : str = Field(
        min_length=1,
        max_length=MEDIUM_CHAR_SIZE,
    )
    
    email : EmailStr
    
    password : str = Field(
        min_length=1,
        max_length=LONG_CHAR_SIZE
    )
    
    campus_id : UUID
    
    
    
class SimpleUserInfos(BaseModel):
    name : str
    photo_url : None | str
    groups : list[GroupSchema]
    email : EmailStr
    