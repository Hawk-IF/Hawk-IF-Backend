from pydantic import BaseModel , Field , EmailStr

from core.schemas import BaseSystemSchema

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
    registration : str
    email : EmailStr
    
    groups : list[GroupSchema]
    
class SimpleUserInfos(BaseModel):
    name : str
    photo_url : None | str
    groups : list[GroupSchema]
    