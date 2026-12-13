from sqlmodel import Session

from api.account.groups import SystemGroups
from api.account.models import User
from api.account.repositories import GroupRepository, UserRepository
from api.account.security import get_password_hash, system_password_hash
from api.core.environments import get_environment_is_equal
from api.organization.models import Campus, Institution
from api.organization.repositories import CampusRepository, InstitutionRepository

is_dev_environment = get_environment_is_equal("development")

def create_groups(session : Session):
    system_groups = [
        group.value
        for group in list(SystemGroups)
    ]    
    
    repository = GroupRepository(session)
    for group in system_groups:
        repository.get_or_create(name=group)
    
    session.commit()
    
def create_base_system_admin(session : Session):
    institution_repository = InstitutionRepository(session)
    institution = institution_repository.get_or_create(
        name="Instituto Federal de Educação, Ciência e Tecnologia do Rio Grande do Norte",
        acronym="IFRN"
    )[0]
    
    campus_repository = CampusRepository(session)
    campus = campus_repository.get_or_create(
        name="CAMPUS PAU DOS FERROS",
        acronym = "PF",
        institution_id=institution.id
    )[0]
    
    user_repository = UserRepository(session)
    user_repository.get_or_create(
        name="admin",
        email="admin@example.com",
        registration="00000000000",
        password = get_password_hash("admin" , system_password_hash),
        is_staff=True,
        campus_id=campus.id
    )
        
    session.commit()
    
def setup(
    session: Session,
) -> None:
    create_groups(session)
    if is_dev_environment:
        create_base_system_admin(session)