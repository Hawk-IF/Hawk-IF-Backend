from uuid import UUID

from sqlmodel import Session, select , func , col

from api.core.repository import BaseRepository
from api.organization.models import Campus, Floor, Institution, Section


class CampusRepository(BaseRepository[Campus]):
    def __init__(self, session: Session):
        super().__init__(Campus, session , get_create_keys=["name","acronym"])
        
class FloorRepository(BaseRepository[Floor]):
    def __init__(self, session: Session):
        super().__init__(Floor, session , [Section])
    
    def base_select(self):
        return select(self.model).join(Section)
    
    def base_count(self):
        return select(func.count(col(self.model.id))).join(Section)
    
    def get_by_id(self, id , campus_id : UUID):
        query = self.base_select().where(self.model.id == id , Section.campus_id == campus_id)
        result = self.session.exec(query).first()
        
        if result is None:
            self._raise_not_found()
            
        return result

class InstitutionRepository(BaseRepository[Institution]):
    def __init__(self, session: Session):
        super().__init__(Institution, session , get_create_keys=["name","acronym"])

class SectionRepository(BaseRepository[Section]):
    def __init__(self, session: Session):
        super().__init__(Section, session)    
