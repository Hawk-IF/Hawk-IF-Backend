from sqladmin import ModelView
from sqlalchemy.orm import defaultload, joinedload
from sqlmodel import select

from api.organization.models import Campus, Floor, Section
from api.rooms.models import Device, Room

category = "Rooms"


class RoomAdmin(ModelView, model=Room):
    name = "Room"
    name_plural = "Rooms"
    icon = "fa-solid fa-door-open"
    category = category
    
    column_list = [Room.floor , Room.name , Room.number]
    column_searchable_list = [Room.id,Room.name, Room.number , Room.type]
    
    column_formatters = {
        Room.floor : lambda model , table : f"{model.floor.section} - {model.floor.section.campus.name} - {model.floor.section.campus.institution.acronym}"
    }
    

    def list_query(self, request):
        return select(self.model).options(
            defaultload(Room.floor)
            .joinedload(Floor.section)
            .joinedload(Section.campus)
            .joinedload(Campus.institution)
        )
        

class DeviceAdmin(ModelView, model=Device):
    name = "Device"
    name_plural = "Devices"
    icon = "fa-solid fa-microchip"
    category = category
    
    column_list = [Device.room , Device.name , Device.ip]
    column_searchable_list = [Device.room , Device.name , Device.ip]
    
    column_formatters = {
        Device.room: lambda model, table: (
            f"{model.room.floor.section.campus.institution.acronym} - "
            f"{model.room.floor.section.campus.acronym} - "
            f"{model.room.number}"
            if model.room is not None
            else "Sem sala"
        )
    }
    
    def list_query(self, request):
        return select(self.model).options(
            defaultload(Device.room)
            .joinedload(Room.floor)
            .joinedload(Floor.section)
            .joinedload(Section.campus)
            .joinedload(Campus.institution)
        )

def register_rooms_admin(admin):
    admin.add_view(RoomAdmin)
    admin.add_view(DeviceAdmin)
