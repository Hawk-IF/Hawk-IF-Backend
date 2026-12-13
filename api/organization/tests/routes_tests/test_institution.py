
from uuid import uuid4

from api.core.constants import MEDIUM_CHAR_SIZE, SHORT_CHAR_SIZE
from api.organization.tests.factories import InstitutionFactory


class TestInstitutionCreateView:
    url = "/organization/institutions/"

    def test_create_institution(self, client):
        data = {
            "name": "Instituto Federal do Rio Grande do Norte",
            "acronym": "IFRN",
        }

        response = client.post(self.url, json=data)

        assert response.status_code == 201

        response_data = response.json()

        assert response_data["name"] == data["name"]
        assert response_data["acronym"] == data["acronym"]
        assert "id" in response_data

    def test_create_institution_with_invalid_data(self, client):
        data = {
            "name": "Instituto Federal do Rio Grande do Norte",
        }

        response = client.post(self.url, json=data)

        assert response.status_code == 422

    def test_create_institution_with_missing_fields(self, client):
        response = client.post(self.url, json={})

        assert response.status_code == 422

    def test_create_institution_with_empty_name(self, client):
        data = {
            "name": "",
            "acronym": "IFRN",
        }

        response = client.post(self.url, json=data)

        assert response.status_code == 422

    def test_create_institution_with_empty_acronym(self, client):
        data = {
            "name": "Instituto Federal do Rio Grande do Norte",
            "acronym": "",
        }

        response = client.post(self.url, json=data)

        assert response.status_code == 422

    def test_create_institution_with_name_above_max_length(self, client):
        data = {
            "name": "A" * (MEDIUM_CHAR_SIZE + 1),
            "acronym": "IFRN",
        }

        response = client.post(self.url, json=data)

        assert response.status_code == 422

    def test_create_institution_with_acronym_above_max_length(self, client):
        data = {
            "name": "Instituto Federal do Rio Grande do Norte",
            "acronym": "A" * (SHORT_CHAR_SIZE + 1),
        }

        response = client.post(self.url, json=data)

        assert response.status_code == 422


class TestInstitutionListView:
    url = "/organization/institutions/"

    def get_institutions(self):
        return InstitutionFactory(), InstitutionFactory()

    def test_list_institutions(self, client):
        self.get_institutions()

        response = client.get(self.url)

        assert response.status_code == 200

        response_data = response.json()

        assert response_data["total"] == 2
        assert len(response_data["data"]) == 2

    def test_list_empty_institutions(self, client):
        response = client.get(self.url)

        assert response.status_code == 200

        response_data = response.json()

        assert response_data["total"] == 0
        assert len(response_data["data"]) == 0

    def test_list_institutions_with_limit(self, client):
        for _ in range(5):
            InstitutionFactory()

        response = client.get(self.url, params={"limit": 2})

        assert response.status_code == 200

        response_data = response.json()

        assert response_data["total"] == 5
        assert len(response_data["data"]) == 2

    def test_list_institutions_with_invalid_limit(self, client):
        response = client.get(self.url, params={"limit": 0})

        assert response.status_code == 422

    def test_list_institutions_with_limit_above_maximum(self, client):
        response = client.get(self.url, params={"limit": 51})

        assert response.status_code == 422

    def test_list_institutions_with_negative_offset(self, client):
        response = client.get(self.url, params={"offset": -1})

        assert response.status_code == 422


class TestInstitutionDetailView:
    url = "/organization/institutions/"

    def get_url(self, institution_id):
        return f"{self.url}{institution_id}/"

    def test_get_institution(self, client):
        institution = InstitutionFactory()

        response = client.get(self.get_url(institution.id))

        assert response.status_code == 200

        response_data = response.json()

        assert response_data["id"] == str(institution.id)
        assert response_data["name"] == institution.name
        assert response_data["acronym"] == institution.acronym

    def test_get_nonexistent_institution(self, client):
        institution_id = uuid4()

        response = client.get(self.get_url(institution_id))

        assert response.status_code == 404

    def test_get_institution_with_invalid_id(self, client):
        response = client.get(self.get_url("invalid-uuid"))

        assert response.status_code == 422


class TestInstitutionUpdateView:
    url = "/organization/institutions/"

    def get_url(self, institution_id):
        return f"{self.url}{institution_id}/"

    def test_update_institution(self, client):
        institution = InstitutionFactory()

        data = {
            "name": "Instituto Federal do Rio Grande do Norte",
            "acronym": "IFRN",
        }

        response = client.patch(
            self.get_url(institution.id),
            json=data,
        )

        assert response.status_code == 200

        response_data = response.json()

        assert response_data["name"] == data["name"]
        assert response_data["acronym"] == data["acronym"]

    def test_update_institution_name_only(self, client):
        institution = InstitutionFactory()

        original_acronym = institution.acronym

        data = {"name": "Instituto Federal do RN"}

        response = client.patch(
            self.get_url(institution.id),
            json=data,
        )

        assert response.status_code == 200

        response_data = response.json()

        assert response_data["name"] == data["name"]
        assert response_data["acronym"] == original_acronym

    def test_update_institution_acronym_only(self, client):
        institution = InstitutionFactory()

        original_name = institution.name

        data = {"acronym": "IFRN"}

        response = client.patch(
            self.get_url(institution.id),
            json=data,
        )

        assert response.status_code == 200

        response_data = response.json()

        assert response_data["acronym"] == data["acronym"]
        assert response_data["name"] == original_name

    def test_update_institution_with_empty_data(self, client):
        institution = InstitutionFactory()

        response = client.patch(
            self.get_url(institution.id),
            json={},
        )

        assert response.status_code == 422
        assert response.json()["detail"] == "data can't be blank"

    def test_update_nonexistent_institution(self, client):
        response = client.patch(
            self.get_url(uuid4()),
            json={"name": "Instituição Inexistente"},
        )

        assert response.status_code == 404

    def test_update_institution_with_empty_name(self, client):
        institution = InstitutionFactory()

        response = client.patch(
            self.get_url(institution.id),
            json={"name": ""},
        )

        assert response.status_code == 422

    def test_update_institution_with_empty_acronym(self, client):
        institution = InstitutionFactory()

        response = client.patch(
            self.get_url(institution.id),
            json={"acronym": ""},
        )

        assert response.status_code == 422

    def test_update_institution_with_name_above_max_length(self, client):
        institution = InstitutionFactory()

        response = client.patch(
            self.get_url(institution.id),
            json={"name": "A" * (MEDIUM_CHAR_SIZE + 1)},
        )

        assert response.status_code == 422

    def test_update_institution_with_acronym_above_max_length(self, client):
        institution = InstitutionFactory()

        response = client.patch(
            self.get_url(institution.id),
            json={"acronym": "A" * (SHORT_CHAR_SIZE + 1)},
        )

        assert response.status_code == 422

    def test_update_institution_with_invalid_id(self, client):
        response = client.patch(
            self.get_url("invalid-uuid"),
            json={"name": "Instituição"},
        )

        assert response.status_code == 422



class TestInstitutionDeleteView:
    url = "/organization/institutions/"

    def get_url(self, institution_id):
        return f"{self.url}{institution_id}/"

    def test_delete_institution(self, client):
        institution = InstitutionFactory()

        response = client.delete(self.get_url(institution.id))

        assert response.status_code == 204

        response = client.get(self.get_url(institution.id))

        assert response.status_code == 404

    def test_delete_nonexistent_institution(self, client):
        institution_id = uuid4()

        response = client.delete(self.get_url(institution_id))

        assert response.status_code == 404

    def test_delete_institution_with_invalid_id(self, client):
        response = client.delete(self.get_url("invalid-uuid"))

        assert response.status_code == 422