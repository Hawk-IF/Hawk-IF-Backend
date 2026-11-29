import sys
from pathlib import Path
from sqlmodel import Session
from sqlalchemy import delete

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    
from api.rooms.models import Device , Room
from api.organization.models import Floor , Section , Campus , Institution
from api.account.models import User , Group , UserGroups
    
from configs.database import engine

with Session(engine) as session:
    session.exec(delete(Device))
    session.exec(delete(Room))
    session.exec(delete(Floor))
    session.exec(delete(Section))
    
    session.exec(delete(UserGroups))
    session.exec(delete(User))
    session.exec(delete(Group))
    
    session.exec(delete(Campus))
    session.exec(delete(Institution))
    
    
    session.commit()

print("db limpo")