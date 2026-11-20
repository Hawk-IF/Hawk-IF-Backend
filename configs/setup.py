from sqlmodel import Session

from account import models
from account.repositories import GroupRepository


def create_groups(session : Session):
    system_groups = [
        "teacher","coordinator","coads","student"
    ]
    
    repository = GroupRepository(session)
    for group in system_groups:
        repository.get_or_create(models.Group(name=group))
    
    session.commit()

def setup(session: Session) -> None:
    create_groups(session)