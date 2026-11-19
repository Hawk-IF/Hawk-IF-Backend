from uuid import UUID, uuid4

import pytest
from faker import Faker
from fastapi.testclient import TestClient
from sqlmodel import Session

from core.constants import MEDIUM_CHAR_SIZE, SHORT_CHAR_SIZE
from core.tests.utils import ModelFactory, get_loc
from organization.models import Campus, Institution
from organization.repositories import CampusRepository
from organization.schemas import CampusRead

url = "/organization/campuses/"


@pytest.fixture
def campus_data(faker: Faker, institution_model: Institution) -> dict[str, str]:
    return {
        "name": faker.pystr(min_chars=5, max_chars=15),
        "acronym": faker.pystr(min_chars=2, max_chars=5),
        "institution_id": str(institution_model.id),
    }


@pytest.fixture
def campus_model(session: Session, campus_data: dict[str, str]) -> Campus:
    model_data = {**campus_data, "institution_id": UUID(campus_data["institution_id"])}
    return ModelFactory(Campus, session).create([model_data])[0]


class TestCreateCampusRoute:
    def test_create_campus_with_correct_data(
        self, client: TestClient, campus_data: dict[str, str], session: Session
    ):
        response = client.post(url, json=campus_data)
        data = response.json()

        assert response.status_code == 201
        assert data["name"] == campus_data["name"]
        assert data["acronym"] == campus_data["acronym"]
        assert data["institution_id"] == str(campus_data["institution_id"])
        assert data["id"] is not None
        assert CampusRead(**data)
        assert CampusRepository(session).exists_by(id=UUID(data["id"]))

    def test_create_campus_without_data(self, client: TestClient):
        response = client.post(url, json={})

        assert response.status_code == 422

    @pytest.mark.parametrize(
        ("field", "invalid_value"),
        [
            ("name", "x" * (MEDIUM_CHAR_SIZE + 1)),
            ("name", ""),
            ("acronym", "x" * (SHORT_CHAR_SIZE + 1)),
            ("acronym", ""),
        ],
    )
    def test_create_campus_with_invalid_name_or_acronym(
        self,
        client: TestClient,
        campus_data: dict[str, str],
        field: str,
        invalid_value: str,
    ):
        data = {**campus_data, field: invalid_value}
        response = client.post(url, json=data)

        assert response.status_code == 422
        loc = get_loc(response)
        assert field in loc

    def test_create_campus_with_invalid_institution_id(
        self, client: TestClient, campus_data: dict[str, str]
    ):
        data = {**campus_data, "institution_id": "invalid-uuid"}
        response = client.post(url, json=data)

        assert response.status_code == 422
        loc = get_loc(response)
        assert "institution_id" in loc

    def test_create_campus_with_existing_name_and_institution(
        self, client: TestClient, campus_model: Campus, campus_data: dict[str, str]
    ):
        data = {
            **campus_data,
            "name": campus_model.name,
            "acronym": "different-acronym",
        }

        response = client.post(url, json=data)

        assert response.status_code == 409

    def test_create_campus_with_existing_acronym_name_and_institution(
        self, client: TestClient, campus_model: Campus, campus_data: dict[str, str]
    ):
        data = {
            **campus_data,
            "name": campus_model.name,
            "acronym": campus_model.acronym,
        }

        response = client.post(url, json=data)

        assert response.status_code == 409


class TestListCampusesRoute:
    def test_list_campuses(self, client: TestClient, campus_model: Campus):
        response = client.get(url)
        data = response.json()

        assert response.status_code == 200
        assert any(campus["id"] == str(campus_model.id) for campus in data)
        assert all(CampusRead(**campus) for campus in data)


class TestCampusDetailRoute:
    def test_campus_detail(self, client: TestClient, campus_model: Campus):
        response = client.get(url + str(campus_model.id))
        data = response.json()

        assert response.status_code == 200
        assert CampusRead(**data)
        assert data["id"] == str(campus_model.id)

    def test_campus_detail_not_found(self, client: TestClient):
        response = client.get(url + str(uuid4()))
        data = response.json()

        assert response.status_code == 404
        assert data["detail"].lower() == "campus not found"

    def test_campus_detail_with_invalid_id(self, client: TestClient):
        response = client.get(url + "invalid-id")

        assert response.status_code == 422
        loc = get_loc(response)
        assert "campus_id" in loc and "path" in loc


class TestUpdateCampusRoute:
    def test_update_campus(
        self,
        client: TestClient,
        campus_model: Campus,
        campus_data: dict[str, str],
        session: Session,
    ):
        data = {**campus_data, "name": "updated-campus"}
        response = client.patch(url + str(campus_model.id), json=data)
        stored_campus = CampusRepository(session).get_by_id(campus_model.id)

        assert response.status_code == 200
        assert response.json()["name"] == data["name"]
        assert stored_campus.name == data["name"]

    @pytest.mark.parametrize(
        ("field", "invalid_value"),
        [
            ("name", "x" * (MEDIUM_CHAR_SIZE + 1)),
            ("name", ""),
            ("acronym", "x" * (SHORT_CHAR_SIZE + 1)),
            ("acronym", ""),
        ],
    )
    def test_update_campus_with_invalid_name_or_acronym(
        self,
        client: TestClient,
        campus_model: Campus,
        campus_data: dict[str, str],
        field: str,
        invalid_value: str,
    ):
        data = {**campus_data, field: invalid_value}
        response = client.patch(url + str(campus_model.id), json=data)

        assert response.status_code == 422
        loc = get_loc(response)
        assert field in loc

    def test_update_campus_without_data(
        self, client: TestClient, campus_model: Campus
    ):
        response = client.patch(url + str(campus_model.id), json={})

        assert response.status_code == 422

    def test_update_campus_with_existing_value(
        self,
        client: TestClient,
        campus_model: Campus,
        campus_data: dict[str, str],
        session: Session,
    ):
        existing_data = {
            **campus_data,
            "name": "existing-campus",
            "acronym": "existing",
        }
        updated_data = {
            **campus_data,
            "name": "other-campus",
            "acronym": "other",
        }
        model_data = {
            **existing_data,
            "institution_id": UUID(existing_data["institution_id"]),
        }
        other_campus = ModelFactory(Campus, session).create([model_data])[0]
        updated_data["name"] = other_campus.name

        response = client.patch(url + str(campus_model.id), json=updated_data)

        assert response.status_code == 409
        
    def test_update_campus_not_found(
        self, client: TestClient, campus_data: dict[str, str]
    ):
        response = client.patch(url + str(uuid4()), json=campus_data)

        assert response.status_code == 404

    def test_update_campus_with_invalid_id(
        self, client: TestClient, campus_data: dict[str, str]
    ):
        response = client.patch(url + "invalid-id", json=campus_data)

        assert response.status_code == 422
        loc = get_loc(response)
        assert "campus_id" in loc and "path" in loc


class TestDeleteCampusRoute:
    def test_delete_campus(
        self, client: TestClient, campus_model: Campus, session: Session
    ):
        response = client.delete(url + str(campus_model.id))

        assert response.status_code == 204
        assert CampusRepository(session).exists_by(id=campus_model.id) is False

    def test_delete_campus_not_found(self, client: TestClient):
        response = client.delete(url + str(uuid4()))
        data = response.json()

        assert response.status_code == 404
        assert data["detail"].lower() == "campus not found"

    def test_delete_campus_with_invalid_id(self, client: TestClient):
        response = client.delete(url + "invalid-id")

        assert response.status_code == 422
        loc = get_loc(response)
        assert "campus_id" in loc and "path" in loc
