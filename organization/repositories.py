from sqlmodel import Session

from organization.models import Campus , Floor , Institution , Section
from core.repository import BaseRepository


class CampusRepository(BaseRepository[Campus]):
    def __init__(self, session: Session):
        super().__init__(Campus, session)

class FloorRepository(BaseRepository[Floor]):
    def __init__(self, session: Session):
        super().__init__(Floor, session)

class InstitutionRepository(BaseRepository[Institution]):
    def __init__(self, session: Session):
        super().__init__(Institution, session)

class SectionRepository(BaseRepository[Section]):
    def __init__(self, session: Session):
        super().__init__(Section, session)
