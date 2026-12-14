from uuid import UUID

from sqlalchemy.orm import selectinload
from sqlmodel import Session, func, select , col

from api.core.repository import BaseRepository
from api.organization.models import Floor, Section
from api.rooms.models import Device, Room , RoomsStatus


class RoomRepository(BaseRepository[Room]):
    def __init__(self, session: Session):
        super().__init__(Room, session,[Room,Section])

    def base_select(self):
        return select(self.model).join(self.model.floor).join(Floor.section).options(selectinload(self.model.floor))
    
    def base_count(self):
        return select(func.count(col(self.model.id))).join(self.model.floor).join(Floor.section)
    
    def get_by_id(self, id , campus_id : UUID)->Room:
        query = self.base_select().where(self.model.id == id , Section.campus_id == campus_id)
        result = self.session.exec(query).first()
        
        if result is None:
            self._raise_not_found()
            
        return result
    
    def get_quantity_by_status(self , campus_id):
        query = (
            select(
                self.model.status,
                func.count(self.model.status)
            )
            .join(self.model.floor)
            .join(Floor.section)
            .where(Section.campus_id == campus_id)
            .group_by(self.model.status)
            
        )
        
        return self.session.exec(query).all()
    
    def filter(
        self, 
        campus_id : UUID,
        limit : int = 10,
        offset : int = 0,
        name : str | None = None ,
        floors : list[UUID] = [], 
        status : list[RoomsStatus] = []
    ):
        query = []
        
        if name is not None:
            query.append(
                self.model.name.ilike(f"%{name}%")
            )
        
        if len(floors):
            query.append(
                self.model.floor_id.in_(floors)
            )
        
        if len(status):
            query.append(
                self.model.status.in_(status)
            )
        
        
            
        data = self.session.exec(self.base_select().where(*query,Section.campus_id == campus_id).limit(limit).offset(offset)).all()
        total = self.session.exec(self.base_count().where(*query,Section.campus_id == campus_id)).first()
        
        return {
            "total" : total,
            "data" : data
        }
        
        

class DeviceRepository(BaseRepository[Device]):
    def __init__(self, session: Session):
        super().__init__(Device, session)

    
    def get_by_id(self, id: UUID, campus_id: UUID) -> Device:
        query = (
            select(self.model)
            .where(
                self.model.id == id,
                self.model.campus_id == campus_id,
            )
        )

        result = self.session.exec(query).first()

        if result is None:
            self._raise_not_found()

        return result

    def get_all_by_campus(
        self,
        campus_id: UUID,
        limit: int = 10,
        offset: int = 0,
    ) -> list[Device]:
        query = (
            select(self.model)
            .where(self.model.campus_id == campus_id)
            .offset(offset)
            .limit(limit)
        )

        return self.session.exec(query).all()    
        
    