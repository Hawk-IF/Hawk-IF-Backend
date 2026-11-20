from uuid import UUID

from fastapi import APIRouter, Response, status

from organization.deps import section_repository_dep
from organization.models import Section
from organization.schemas import SectionCreate, SectionRead, SectionUpdate

from core.utils import valid_updated_data

router = APIRouter(tags=["Sections"])


@router.post(
    "/sections/",
    response_model=SectionRead,
    status_code=status.HTTP_201_CREATED,
)
def create_section(
    data: SectionCreate, repository: section_repository_dep
) -> Section:
    return repository.create(Section(**data.model_dump()))


@router.get("/sections/", response_model=list[SectionRead])
def get_sections(repository: section_repository_dep) -> list[Section]:
    return repository.get_all()


@router.get("/sections/{section_id}/", response_model=SectionRead)
def get_section(section_id: UUID, repository: section_repository_dep) -> Section:
    return repository.get_by_id(section_id)


@router.patch("/sections/{section_id}/", response_model=SectionRead)
def update_section(
    section_id: UUID, data: SectionUpdate, repository: section_repository_dep
) -> Section:
    repository.get_by_id(section_id)
    not_none_data = valid_updated_data(data)
    return repository.update_by_id(section_id, not_none_data)


@router.delete("/sections/{section_id}/", status_code=status.HTTP_204_NO_CONTENT)
def delete_section(section_id: UUID, repository: section_repository_dep) -> Response:
    repository.delete_by_id(section_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
