import sqlalchemy as sa
from sqlmodel import Field , Relationship
from uuid import UUID

from api.core.models import BaseModel
from api.core.constants import MEDIUM_CHAR_SIZE

from api.organization.models import Campus

class IntegrationClient(BaseModel,table=True):
    __tablename__ = "integration_client"
    
    name : str = Field(
        unique=True,
        nullable=False,
        max_length=MEDIUM_CHAR_SIZE,
    )
    
    api_key : str = Field(
        sa_column=sa.Column(sa.Text,nullable=False)
    )
    
    campus_id : UUID = Field(foreign_key="campuses.id",nullable=False)
    
    is_active : bool = Field(
        default=True
    )
    
    campus : Campus = Relationship(
        back_populates="integrations",
    )