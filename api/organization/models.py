import uuid
from typing import TYPE_CHECKING, List

from sqlalchemy import UniqueConstraint
from sqlmodel import Field, Relationship

from api.core.constants import MEDIUM_CHAR_SIZE, SHORT_CHAR_SIZE
from api.core.models import BaseModel

if TYPE_CHECKING:
    from api.account.models import User
    from api.integrations.models import IntegrationClient
    from api.rooms.models import Device, Room

class Institution(BaseModel, table=True):
    __tablename__ = "institutions"

    name: str = Field(unique=True, nullable=False, max_length=MEDIUM_CHAR_SIZE)
    acronym: str = Field(unique=True, nullable=False, max_length=SHORT_CHAR_SIZE)

    campuses: List["Campus"] = Relationship(
        back_populates="institution", 
        sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )
    
    def __str__(self):
        return self.acronym

class Campus(BaseModel, table=True):
    __tablename__ = "campuses"
    
    __table_args__ = (
        UniqueConstraint("name","institution_id",name="uq_name_campus_institution"),
        UniqueConstraint("name","institution_id","acronym",name="uq_name_acronym_campus_institution"),
    )

    name: str = Field(nullable=False, max_length=MEDIUM_CHAR_SIZE)
    acronym: str = Field(nullable=False, max_length=SHORT_CHAR_SIZE)
    
    institution_id: uuid.UUID = Field(foreign_key="institutions.id", nullable=False)

    institution: Institution = Relationship(back_populates="campuses")
    sections: List["Section"] = Relationship(
        back_populates="campus", 
        sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )
    devices: list["Device"] = Relationship(back_populates="campus")
    users : list["User"] = Relationship(back_populates="campus")
    integrations : list["IntegrationClient"] = Relationship(
        back_populates="campus",  
    )
    


class Section(BaseModel, table=True):
    __tablename__ = "sections"

    __table_args__ = (
        UniqueConstraint("name","campus_id",name="uq_name_and_campus_section"),
    )

    name: str = Field(nullable=False, max_length=MEDIUM_CHAR_SIZE)
    
    campus_id: uuid.UUID = Field(foreign_key="campuses.id", nullable=False)

    campus: Campus = Relationship(back_populates="sections")
    
    floors: List["Floor"] = Relationship(
        back_populates="section", 
        sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )
    
    def __str__(self):
        return self.name


class Floor(BaseModel, table=True):
    __tablename__ = "floors"
    
    __table_args__ = (
        UniqueConstraint("number","section_id",name="uq_number_and_section_floor"),
    )

    number: int = Field(default=0, nullable=False , ge=0)
    
    section_id: uuid.UUID = Field(foreign_key="sections.id", nullable=False)
    
    section: Section = Relationship(back_populates="floors")
    rooms: list["Room"] = Relationship(back_populates="floor")