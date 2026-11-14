from sqlmodel import SQLModel , Session

from account import models


def create_groups(session : Session):
    system_groups = [
        "teacher","coordinator","coads","student"
    ]
    
    for group in system_groups:
        session.add(models.Group(name=group))
    
    session.commit()

def setup(engine , session):
    
    SQLModel.metadata.create_all(engine)
    #create_groups(session)