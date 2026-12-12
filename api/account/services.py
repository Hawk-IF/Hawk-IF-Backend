
from api.account.groups import SystemGroups
from api.account.models import User
from api.account.repositories import GroupRepository, UserRepository
from api.account.schemas.suap_schemas import SuapUser
from api.organization.repositories import CampusRepository, InstitutionRepository


async def get_suap_user(oauth , token):
    res = await oauth.suap.get("rh/eu/",token=token)
    res.raise_for_status()
    user_data = res.json()
    
    return SuapUser(**user_data)

def sync_user_data(
    repository : UserRepository , 
    institution_repository : InstitutionRepository,
    campus_repository : CampusRepository,
    data : SuapUser
    
)-> User | None:
    user= repository.get_first(email = data.email_academico , registration = data.identificacao)
    if user is not None:
        return user
    
    institution = institution_repository.get_first(acronym="IFRN")
    
    
    campus = campus_repository.get_first(
        acronym = data.campus,
        institution_id=institution.id
    )
    
    user = User(
        name=data.nome,
        email=data.email_academico,
        photo_url=data.foto,
        registration=data.identificacao,
        campus_id=campus.id,
    )
    
    return repository.create(user)
    