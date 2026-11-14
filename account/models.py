from uuid import UUID
from datetime import datetime
from typing import Optional
from sqlmodel import Field, Column , UniqueConstraint , Relationship
import sqlalchemy as sa

from core.models import BaseModel
from core.constants import LONG_CHAR_SIZE , SHORT_CHAR_SIZE , REGISTRATION_CHAR_SIZE

# Relations
class UserGroups(BaseModel,table=True):
    
    __tablename__ = "user_groups"
    
    __table_args__ = (
        UniqueConstraint("user_id","group_id",name="uq_user_group"),
    )
    
    user_id : UUID = Field(nullable=False,foreign_key="users.id")
    group_id : UUID = Field(nullable=False,foreign_key="groups.id")


# Models
class User(BaseModel, table=True):
    __tablename__ = "users"

    name: str = Field(nullable=False, max_length=LONG_CHAR_SIZE)
    photo_url: Optional[str] = Field(default=None, sa_column=Column(sa.Text))
    registration: str = Field(nullable=False, unique=True, max_length=REGISTRATION_CHAR_SIZE)
    email: str = Field(nullable=False, unique=True, max_length=LONG_CHAR_SIZE)
    campus_id: UUID = Field(nullable=False, index=True)
    last_login: Optional[datetime] = Field(default=None)
    is_staff: bool = Field(default=False, nullable=False)
    
    groups : list["Group"] = Relationship(back_populates="users",link_model=UserGroups)


class Group(BaseModel, table=True):
    __tablename__ = "groups"

    name: str = Field(nullable=False , unique=True , max_length=SHORT_CHAR_SIZE)

    users : list[User] = Relationship(back_populates="groups",link_model=UserGroups)