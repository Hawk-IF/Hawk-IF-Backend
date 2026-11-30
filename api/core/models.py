import uuid
from datetime import datetime
from typing import Optional

import sqlalchemy as sa
from sqlmodel import Field, SQLModel

from api.core.datetime import get_datetime_now


class BaseModel(SQLModel):
    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        nullable=False,
        sa_column_kwargs={"server_default": sa.text("gen_random_uuid()")},
    )
    created_at: datetime = Field(
        default_factory=get_datetime_now,
        nullable=False,
    )
    updated_at: datetime = Field(
        default_factory=get_datetime_now,
        nullable=False,
        sa_column_kwargs={"onupdate": get_datetime_now},
    )
    
    created_by: Optional[uuid.UUID] = Field(default=None, nullable=True)
    updated_by: Optional[uuid.UUID] = Field(default=None, nullable=True)
    
    