from uuid import uuid4

from api.account.groups import SystemGroups
from api.core.constants import SHORT_CHAR_SIZE
from api.core.tests.mixins import VerifyViewPermission
from api.organization.tests.factories import CampusFactory, InstitutionFactory


class TestCampusCreateView(VerifyViewPermission):
    url = "/organization/campuses/"

    allowed_groups = [
        SystemGroups.INSTITUTION_COORDINATOR,
    ]

    not_allowed_groups = [
        group
        for group in SystemGroups
        if group != SystemGroups.INSTITUTION_COORDINATOR
    ]

    def verify_permission_client_req(self, client):
        institution = InstitutionFactory()

        data = {
            "name": "Campus Pau dos Ferros",
            "acronym": "PF",
            "institution_id": str(institution.id),
        }

        return client.post(self.url, json=data)

    def test_create_campus(self, client, institution_coordinator):
        institution = InstitutionFactory()


        data = {
            "name": "Campus Pau dos Ferros",
            "acronym": "PF",
            "institution_id": str(institution.id),
        }

        response = client.post(self.url, json=data)

        assert response.status_code == 201

        response_data = response.json()

        assert response_data["name"] == data["name"]
        assert response_data["acronym"] == data["acronym"]
        assert response_data["institution_id"] == data["institution_id"]
        assert "id" in response_data

    def test_create_campus_with_missing_fields(self, client, institution_coordinator):

        response = client.post(self.url, json={})

        assert response.status_code == 422

    def test_create_campus_with_empty_fields(self, client, institution_coordinator):
        institution = InstitutionFactory()

        data = {
            "name": "",
            "acronym": "",
            "institution_id": str(institution.id),
        }

        response = client.post(self.url, json=data)

        assert response.status_code == 422

    def test_create_campus_with_invalid_institution_id(self, client, institution_coordinator):
        data = {
            "name": "Campus Pau dos Ferros",
            "acronym": "PF",
            "institution_id": "invalid-uuid",
        }

        response = client.post(self.url, json=data)

        assert response.status_code == 422




class TestCampusListView:
    url = "/organization/campuses/"

    def test_list_campuses(self, client):
        CampusFactory()
        CampusFactory()

        response = client.get(self.url)

        assert response.status_code == 200

        response_data = response.json()

        assert response_data["total"] == 2
        assert len(response_data["data"]) == 2

    def test_list_empty_campuses(self, client):
        response = client.get(self.url)

        assert response.status_code == 200

        response_data = response.json()

        assert response_data["total"] == 0
        assert len(response_data["data"]) == 0

    def test_list_campuses_by_institution(self, client):
        institution_a = InstitutionFactory()
        institution_b = InstitutionFactory()

        CampusFactory(institution=institution_a)
        CampusFactory(institution=institution_a)
        CampusFactory(institution=institution_b)

        response = client.get(
            self.url,
            params={"institution_id": str(institution_a.id)},
        )

        assert response.status_code == 200

        response_data = response.json()

        assert response_data["total"] == 2
        assert len(response_data["data"]) == 2

        for campus in response_data["data"]:
            assert campus["institution_id"] == str(institution_a.id)    

    def test_list_campuses_with_limit(self, client):
        for _ in range(5):
            CampusFactory()

        response = client.get(
            self.url,
            params={"limit": 2},
        )

        assert response.status_code == 200

        response_data = response.json()

        assert response_data["total"] == 5
        assert len(response_data["data"]) == 2

    def test_list_campuses_with_invalid_limit(self, client):
        response = client.get(
            self.url,
            params={"limit": 0},
        )

        assert response.status_code == 422

    def test_list_campuses_with_limit_above_maximum(self, client):
        response = client.get(
            self.url,
            params={"limit": 51},
        )

        assert response.status_code == 422

    def test_list_campuses_with_negative_offset(self, client):
        response = client.get(
            self.url,
            params={"offset": -1},
        )

        assert response.status_code == 422    

class TestCampusDetailView:
    url = "/organization/campuses/"

    def get_url(self, campus_id):
        return f"{self.url}{campus_id}/"

    def test_get_campus(self, client):
        campus = CampusFactory()

        response = client.get(self.get_url(campus.id))

        assert response.status_code == 200

        response_data = response.json()

        assert response_data["id"] == str(campus.id)
        assert response_data["name"] == campus.name
        assert response_data["acronym"] == campus.acronym
        assert response_data["institution_id"] == str(campus.institution_id)

    def test_get_nonexistent_campus(self, client):
        campus_id = uuid4()

        response = client.get(self.get_url(campus_id))

        assert response.status_code == 404
        
class TestCampusUpdateView(VerifyViewPermission):
    url = "/organization/campuses/"

    allowed_groups = [
        SystemGroups.INSTITUTION_COORDINATOR,
    ]

    not_allowed_groups = [
        group
        for group in SystemGroups
        if group != SystemGroups.INSTITUTION_COORDINATOR
    ]

    def verify_permission_client_req(self, client):
        campus = CampusFactory()

        return client.patch(
            self.get_url(campus.id),
            json={"name": "Campus Atualizado"},
        )


    def get_url(self, campus_id):
        return f"{self.url}{campus_id}/"

    def test_update_campus(self, client, institution_coordinator):
        campus = CampusFactory()
        institution = InstitutionFactory()

        data = {
            "name": "Campus Atualizado",
            "acronym": "CA",
            "institution_id": str(institution.id),
        }

        response = client.patch(
            self.get_url(campus.id),
            json=data,
        )

        assert response.status_code == 200

        response_data = response.json()

        assert response_data["id"] == str(campus.id)
        assert response_data["name"] == data["name"]
        assert response_data["acronym"] == data["acronym"]
        assert response_data["institution_id"] == data["institution_id"]

    def test_update_campus_partially(self, client, institution_coordinator):
        campus = CampusFactory()

        original_acronym = campus.acronym
        original_institution_id = str(campus.institution_id)

        data = {"name": "Campus Renomeado"}

        response = client.patch(
            self.get_url(campus.id),
            json=data,
        )

        assert response.status_code == 200

        response_data = response.json()

        assert response_data["name"] == data["name"]
        assert response_data["acronym"] == original_acronym
        assert response_data["institution_id"] == original_institution_id

    def test_update_campus_with_empty_data(self, client, institution_coordinator):
        campus = CampusFactory()

        response = client.patch(
            self.get_url(campus.id),
            json={},
        )

        assert response.status_code == 422
        assert response.json()["detail"] == "data can't be blank"

    def test_update_nonexistent_campus(self, client, institution_coordinator):
        response = client.patch(
            self.get_url(uuid4()),
            json={"name": "Campus Inexistente"},
        )

        assert response.status_code == 404

    def test_update_campus_with_empty_name(self, client, institution_coordinator):
        campus = CampusFactory()

        response = client.patch(
            self.get_url(campus.id),
            json={"name": ""},
        )

        assert response.status_code == 422

    def test_update_campus_with_empty_acronym(self, client, institution_coordinator):
        campus = CampusFactory()

        response = client.patch(
            self.get_url(campus.id),
            json={"acronym": ""},
        )

        assert response.status_code == 422  

    def test_update_campus_with_acronym_above_max_length(self, client, institution_coordinator):
        campus = CampusFactory()

        response = client.patch(
            self.get_url(campus.id),
            json={"acronym": "A" * (SHORT_CHAR_SIZE + 1)},
        )

        assert response.status_code == 422   

class TestCampusDeleteView(VerifyViewPermission):
    url = "/organization/campuses/"

    allowed_groups = [
        SystemGroups.INSTITUTION_COORDINATOR,
    ]

    not_allowed_groups = [
        group
        for group in SystemGroups
        if group != SystemGroups.INSTITUTION_COORDINATOR
    ]

    def get_url(self, campus_id):
        return f"{self.url}{campus_id}/"

    def verify_permission_client_req(self, client):
        campus = CampusFactory()

        return client.delete(self.get_url(campus.id))

    def test_delete_campus(self, client, institution_coordinator):
        campus = CampusFactory()
        campus_id = campus.id

        response = client.delete(self.get_url(campus_id))

        assert response.status_code == 204

        response = client.get(self.get_url(campus_id))

        assert response.status_code == 404

    def test_delete_nonexistent_campus(self, client, institution_coordinator):
        response = client.delete(self.get_url(uuid4()))

        assert response.status_code == 404
            


