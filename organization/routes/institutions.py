from uuid import UUID

from fastapi import APIRouter, Response, status , Query


from organization.deps import institution_repository_dep
from organization.models import Institution
from organization.schemas import InstitutionCreate, InstitutionRead, InstitutionUpdate , FilterInstitution

from core.utils import valid_updated_data

from account.decorators import require_groups
from account.groups import SystemGroups

router = APIRouter(tags=["institutions"])

@router.post(
    "/institutions/",
    response_model=InstitutionRead,
    status_code=status.HTTP_201_CREATED,
)
def create_institution(
    data: InstitutionCreate, repository: institution_repository_dep
) -> InstitutionRead:
    return repository.create(Institution(**data.model_dump()))


@router.get(
    "/institutions/",
    response_model=list[InstitutionRead],
)
def get_institutions(
    repository: institution_repository_dep,
    filters : FilterInstitution = Query()
) -> list[InstitutionRead]:
    
    return repository.get_all(
        limit=filters.limit,
        skip=filters.offset
    )

@router.get(
    "/institutions/{institution_id}/",
    response_model=InstitutionRead,
)
def get_institution(
    institution_id: UUID, repository: institution_repository_dep
) -> Institution:
    return repository.get_by_id(institution_id)


@router.patch(
    "/institutions/{institution_id}/",
    response_model=InstitutionRead,
)
def update_institution(
    institution_id: UUID,
    data: InstitutionUpdate,
    repository: institution_repository_dep,
) -> Institution:
    repository.get_by_id(institution_id)
    not_none_data = valid_updated_data(data)
    return repository.update_by_id(institution_id, not_none_data)


@router.delete(
    "/institutions/{institution_id}/",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_institution(
    institution_id: UUID, repository: institution_repository_dep
) -> Response:
    repository.delete_by_id(institution_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
