import sys
from pathlib import Path
from asyncio import run
from httpx import AsyncClient
from sqlmodel import Session

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


from configs.settings import settings
from configs.database import engine

import api.account.models  # noqa: F401
import api.integrations.models  # noqa: F401
import api.rooms.models  # noqa: F401

from api.organization.repositories import CampusRepository , InstitutionRepository

from api.core.constants import SUAP_BASE_URL , SUAP_ACCESS_TOKEN_URL

from api.account.schemas.suap_schemas import CampusSuap


async def login_user(client):
    res = await client.post(
        SUAP_ACCESS_TOKEN_URL,
        data={
            "grant_type" :  "client_credentials",
            "client_id" : settings.SUAP_API_KEY,
            "client_secret" : settings.SUAP_API_KEY_SECRET,
        },
        headers={"Accept": "application/json"}
    )
    
    res.raise_for_status()
    payload = res.json()
    print("client logado")
    return payload.get("access_token")

async def get_campus(client , access_token : str):
    ifrn_campus_url = SUAP_BASE_URL + "rh/unidades-organizacionais/"
    res = await client.get(
        ifrn_campus_url,
        headers={"Authorization" : f"Bearer {access_token}"}
    )
    
    res.raise_for_status()
    data = res.json()
    results = data.get("results",[])
    print(f"campus_encontrados={len(results)}")
    return [CampusSuap(**campus) for campus in results]

async def sync():
    
    campuses = []
    
    async with AsyncClient(timeout=10.0) as client:
        token = await login_user(client)
        campuses = await get_campus(client , token)
    
    with Session(engine) as session:
        institution_repository = InstitutionRepository(session)
        campus_repository = CampusRepository(session)

        IFRN = institution_repository.get_or_create(
            name="Instituto Federal de Educação, Ciência e Tecnologia do Rio Grande do Norte",
            acronym="IFRN"
        )[0]
        
        for campus in campuses:
            new_campus , create = campus_repository.get_or_create(
                name=campus.nome,
                acronym=campus.sigla,
                institution_id=IFRN.id
            )
            
            print(new_campus.name , create)
            
        session.commit()
        print("campus_criados")

run(sync())
