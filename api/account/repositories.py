from sqlmodel import Session

from api.account.models import Group, User
from api.core.repository import BaseRepository


class UserRepository(BaseRepository[User]):
    def __init__(self, session: Session):
        super().__init__(User, session , get_create_keys=["email" , "registration"])

    def get_by_email(self, email: str) -> User:
        user = self.get_first(email = email)
        if not user:
            self._raise_not_found()
        
        return user
    

class GroupRepository(BaseRepository[Group]):
    def __init__(self, session):
        super().__init__(Group, session , get_create_keys=["name"])