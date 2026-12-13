import uuid
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Column, Text, UniqueConstraint
from sqlmodel import Field, Relationship

from api.core.constants import IP_SIZE, MASK_SIZE, MEDIUM_CHAR_SIZE , LONG_CHAR_SIZE
from api.core.models import BaseModel
from api.rooms.enums import DevicesTypes, RoomsStatus, RoomsTypes

if TYPE_CHECKING:
    from api.organization.models import Campus, Floor


class Room(BaseModel, table=True):
    __tablename__ = "rooms"

    __table_args__ = (
        UniqueConstraint("number", "type", "floor_id", name="uq_room_number_type_floor"),
    )

    name: str = Field(nullable=True, index=True,max_length=MEDIUM_CHAR_SIZE)
    number: int = Field(nullable=False,ge=1)
    status: RoomsStatus = Field(default=RoomsStatus.INACCESSIBLE, nullable=False)
    type: RoomsTypes = Field(default=RoomsTypes.CLASSROOM, nullable=False)
    capacity: Optional[int] = Field(default=None, nullable=True,ge=1)
    description : Optional[str] = Field(
        default="",
        sa_column=Column(Text)
    )

    floor_id: uuid.UUID = Field(foreign_key="floors.id", nullable=False, index=True)
    floor: "Floor" = Relationship(back_populates="rooms")
    devices: list["Device"] = Relationship(back_populates="room")

class Device(BaseModel, table=True):
    __tablename__ = "devices"

    name: str = Field(nullable=False, index=True , max_length=MEDIUM_CHAR_SIZE)
    ip: str = Field(max_length=IP_SIZE, nullable=False, unique=True)
    mask: str = Field(max_length=MASK_SIZE, nullable=False)
    type: DevicesTypes = Field(default=DevicesTypes.SENSORS, nullable=False)
    entity_id : str = Field(unique=True , max_length=LONG_CHAR_SIZE , nullable=False)
    
    room_id: Optional[uuid.UUID] = Field(
        default=None,
        foreign_key="rooms.id",
        nullable=True,
        index=True,
    )
    
    room: Optional["Room"] = Relationship(back_populates="devices")

    campus_id: uuid.UUID = Field(
        foreign_key="campuses.id",
        nullable=False,
        index=True,
    )

    campus: "Campus" = Relationship(back_populates="devices")
    