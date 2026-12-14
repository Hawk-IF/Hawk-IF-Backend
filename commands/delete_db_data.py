import sys
from pathlib import Path

from sqlalchemy import delete
from sqlmodel import Session

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    
from api.account.models import Group, User, UserGroups
from api.organization.models import Campus, Floor, Institution, Section
from api.rooms.models import Device, Room
from api.integrations.models import IntegrationClient

from configs.database import engine

with Session(engine) as session:
    session.exec(delete(Device))
    session.exec(delete(Room))
    session.exec(delete(Floor))
    session.exec(delete(Section))
    
    session.exec(delete(UserGroups))
    session.exec(delete(User))
    session.exec(delete(Group))
    
    session.exec(delete(IntegrationClient))
    
    session.exec(delete(Campus))
    session.exec(delete(Institution))
    
    
    session.commit()

print("db limpo")