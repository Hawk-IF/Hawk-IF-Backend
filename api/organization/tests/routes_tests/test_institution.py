import pytest

from api.organization.tests.factories import InstitutionFactory
from api.core.tests.mixins import VerifyLoginRequireMixin
from api.core.tests.utils import login_client

from uuid import uuid4

class TestInstitutionCreateView:

    url = "/organization/institutions/"

    def test_create_institution(self, client):
        data = {
            "name": "Instituto Federal do Rio Grande do Norte",
            "acronym": "IFRN",
        }

        response = client.post(self.url, json=data)

        assert response.status_code ==201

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
        

class TestInstitutionListView():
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
            json=data
        )

        assert response.status_code == 200

        response_data = response.json()

        assert response_data["name"] == data["name"]
        assert response_data["acronym"] == data["acronym"]

    def test_update_nonexistent_institution(self, client):
        institution_id = uuid4()

        data = {
            "name": "Instituto Federal do Rio Grande do Norte",
            "acronym": "IFRN",
        }

        response = client.patch(
            self.get_url(institution_id),
            json=data
        )

        assert response.status_code == 404

class TestInstitutionDeleteView:

    url = "/organization/institutions/"

    def get_url(self, institution_id):
        return f"{self.url}{institution_id}/"

    def test_delete_institution(self, client):
        institution = InstitutionFactory()

        response = client.delete(self.get_url(institution.id))

        assert response.status_code == 204


    def test_delete_nonexistent_institution(self, client):
        institution_id = uuid4()

        response = client.delete(self.get_url(institution_id))
        
        assert response.status_code == 404

