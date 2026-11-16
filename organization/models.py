import uuid
from typing import List
from sqlmodel import Field, Relationship

from core.models import BaseModel
from core.constants import MEDIUM_CHAR_SIZE , SHORT_CHAR_SIZE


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

    name: str = Field(nullable=False, max_length=MEDIUM_CHAR_SIZE)
    acronym: str = Field(nullable=False, max_length=SHORT_CHAR_SIZE)
    
    institution_id: uuid.UUID = Field(foreign_key="institutions.id", nullable=False)

    institution: Institution = Relationship(back_populates="campuses")
    sections: List["Section"] = Relationship(
        back_populates="campus", 
        sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )
    
    def __str__(self):
        return f"{self.institution.acronym} - {self.acronym}"


class Section(BaseModel, table=True):
    __tablename__ = "sections"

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

    number: int = Field(default=0, nullable=False)
    
    section_id: uuid.UUID = Field(foreign_key="sections.id", nullable=False)
    section: Section = Relationship(back_populates="floors")