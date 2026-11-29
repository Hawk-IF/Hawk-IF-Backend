from fastapi import HTTPException
from uuid import UUID

from api.account.models import User

from api.organization.repositories import SectionRepository , FloorRepository
from api.organization.models import Section
from api.organization.schemas import FloorCreate , FloorUpdate

def valid_section_and_user_campus(section : Section , user : User , message : str):
    if section.campus_id != user.campus_id:    
        raise HTTPException(
            status_code=403,
            detail=message
        )
    

def validate_floor_creation(data :FloorCreate , user : User , section_repository : SectionRepository):
    section = section_repository.get_by_id(data.section_id)
    valid_section_and_user_campus(section,user,"you can't create a floor to this campus")
        
    
def validate_update_floor(floor_id : UUID , data :FloorUpdate , user : User , repository : FloorRepository , section_repository : SectionRepository):
    floor = repository.get_by_id(floor_id)
    section = floor.section
    message = "you can't edit a floor to this campus"
    
    valid_section_and_user_campus(section,user,message)
        
    if data.section_id:
        new_section = section_repository.get_by_id(data.section_id)
        valid_section_and_user_campus(new_section,user,message)
        