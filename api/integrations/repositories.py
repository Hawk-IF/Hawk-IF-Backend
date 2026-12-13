
from api.core.repository import BaseRepository

from api.integrations.models import IntegrationClient

class IntegrationRepository(BaseRepository):
    def __init__(self, session):
        super().__init__(IntegrationClient , session)