from sqlmodel import Session , select
from uuid import UUID

from api.organization.models import Campus , Floor , Institution , Section
from api.core.repository import BaseRepository


class CampusRepository(BaseRepository[Campus]):
    def __init__(self, session: Session):
        super().__init__(Campus, session)
        
class FloorRepository(BaseRepository[Floor]):
    def __init__(self, session: Session):
        super().__init__(Floor, session , [Section])
    
    def base_select(self):
        return select(self.model).join(Section)
    
    def get_by_id(self, id , campus_id : UUID):
        query = self.base_select().where(self.model.id == id , Section.campus_id == campus_id)
        result = self.session.exec(query).first()
        
        if result is None:
            self._raise_not_found()
            
        return result

class InstitutionRepository(BaseRepository[Institution]):
    def __init__(self, session: Session):
        super().__init__(Institution, session)

class SectionRepository(BaseRepository[Section]):
    def __init__(self, session: Session):
        super().__init__(Section, session)    
