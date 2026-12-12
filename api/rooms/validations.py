from uuid import UUID

from fastapi import HTTPException

from api.account.models import User
from api.organization.models import Section
from api.organization.repositories import FloorRepository
from api.rooms.schemas import RoomCreate, RoomUpdate


def valid_section_and_user_campus(section : Section , user : User , message : str):
    if section.campus_id != user.campus_id:    
        raise HTTPException(
            status_code=403,
            detail=message
        )

def validate_room_creation(data :RoomCreate , user : User , repository : FloorRepository):
    section = repository.get_or_404(id = data.floor_id).section
    valid_section_and_user_campus(section,user,"you can't create a room to this campus")
    
def validate_update_room(floor_id : UUID , data : dict , user : User , repository : FloorRepository):
    floor = repository.get_by_id(floor_id,user.campus_id)
    section = floor.section
    message = "you can't edit a floor to this campus"
    
    valid_section_and_user_campus(section,user,message)
        
    if data.get("section_id"):
        new_floor = repository.get_by_id(data.section_id , user.campus_id)
        valid_section_and_user_campus(new_floor,user,message)
        