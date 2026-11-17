import pytest
from uuid import uuid4 , UUID
from sqlmodel import Session

from fastapi.testclient import TestClient

from core.tests.utils import CreateDataUtil , get_loc
from core.constants import MEDIUM_CHAR_SIZE , SHORT_CHAR_SIZE , PAGE_SIZE

from organization.models import Institution
from organization.repositories import InstitutionRepository
from organization.schemas import InstitutionRead

url = "/organization/institutions/"

class TestCreateInstitutionRoute:
    
    
    def test_create_institution_with_correct_data(self , client : TestClient , institution_data : dict , session : Session):
        response = client.post(
            url,json=institution_data
        )
        
        data = response.json()
        
        assert response.status_code == 201
        assert data["name"] == institution_data.get("name")
        assert data["acronym"] == institution_data.get("acronym")
        assert data["id"] is not None
        assert InstitutionRead(**data)
        assert InstitutionRepository(session).exists_by(id=UUID(data["id"]))
        
        
    def test_create_institution_without_data(self ,  client : TestClient):
        response = client.post(
            url , json={}
        )
        
        assert response.status_code == 422
 

    def test_create_institution_with_invalid_name(self , client : TestClient , institution_data : dict , create_data : CreateDataUtil):
        
        institution_data["name"] = create_data.get_text(min_length=MEDIUM_CHAR_SIZE , max_length=MEDIUM_CHAR_SIZE + 10)
        
        response = client.post(
            url , json=institution_data
        )
        
        loc = get_loc(response)        
        
        assert response.status_code == 422
        assert "name" in loc
        
        institution_data["name"] = create_data.get_text(min_length=MEDIUM_CHAR_SIZE , max_length=MEDIUM_CHAR_SIZE + 10)
        
        response = client.post(
            url , json=institution_data
        )
        
        loc = get_loc(response)        
        
        assert response.status_code == 422
        assert "name" in loc
        
    def test_create_institution_with_invalid_acronym(self , client : TestClient , institution_data : dict , create_data : CreateDataUtil):
        
        institution_data["acronym"] = create_data.get_text(min_length= SHORT_CHAR_SIZE, max_length= SHORT_CHAR_SIZE + 10)
        
        response = client.post(
            url , json=institution_data
        )
        
        loc = get_loc(response)
        
        
        assert response.status_code == 422
        assert "acronym" in loc
    
        institution_data["acronym"] = ""
        
        response = client.post(
            url , json=institution_data
        )
        
        loc = get_loc(response)
        
        
        assert response.status_code == 422
        assert "acronym" in loc
        
    def test_create_institution_with_existing_name(self , client : TestClient , institution_model : Institution , faker):
        model_data = institution_model.model_dump()
        data = {"name" : model_data["name"] , "acronym" : faker.text(max_nb_chars=SHORT_CHAR_SIZE)}
        
        response = client.post(
            url , json=data
        )
        
        
        assert response.status_code == 409
        
    def test_create_institution_with_existing_acronym(self , client : TestClient , institution_model : Institution , faker):
        model_data = institution_model.model_dump()
        data = {"name" : faker.text(max_nb_chars=MEDIUM_CHAR_SIZE), "acronym" :  model_data["acronym"]}
        
        response = client.post(
            url , json=data
        )
        
        assert response.status_code == 409
        
        
class TestListInstitutionsRoute:
    
    @pytest.mark.parametrize("institution_model", [PAGE_SIZE] , indirect=True)
    def test_list_institutions_has_limit(self , client : TestClient , institution_model : list[Institution]):
        
        response  =  client.get(url)
        data = response.json()
        
        except_ids = [str(model.id) for model in institution_model]
        
        assert response.status_code == 200
        
        for element in data:
            assert element.get("id") in except_ids  
    
    @pytest.mark.parametrize("institution_model", [PAGE_SIZE * 2] , indirect=True)
    def test_list_institutions_has_limit(self , client : TestClient , institution_model : list[Institution]):
        
        response  =  client.get(url)
        data = response.json()
    
        assert len(data) == PAGE_SIZE   
    
    @pytest.mark.parametrize("institution_model", [PAGE_SIZE * 2] , indirect=True)
    def test_list_institutions_has_dinamic_limit(self , client : TestClient , institution_model : list[Institution]):
        response  =  client.get(url)
        data = response.json()
    
        assert len(data) == PAGE_SIZE

        new_limit = 15
        response = client.get(url + f"?limit={new_limit}")
        data = response.json()
        assert len(data) == new_limit
        
    
    @pytest.mark.parametrize("institution_model", [PAGE_SIZE * 2] , indirect=True)
    def test_list_institutions_has_dinamic_offset(self , client : TestClient , institution_model : list[Institution]):
        new_limit = 15
        expected_quantity = (PAGE_SIZE * 2) - new_limit
        response = client.get(url + f"?limit={new_limit}&offset={new_limit}")
        data = response.json()
        
        first_page_ids =  [str(model.id) for model in institution_model[:new_limit]]
        
        assert len(data) == expected_quantity
        for element in data:
            assert element.get("id") not in first_page_ids 
            
class TestInstitutionDetailRoute:

    def test_institution_detail(self , client : TestClient , institution_model : Institution):
        response = client.get(url + institution_model.id.__str__())
        data = response.json()
        
        assert response.status_code == 200
        InstitutionRead(**data)
    
    def test_if_institution_detail_not_found_is_raised(self , client : TestClient):
        response = client.get(url + uuid4().__str__())
        data = response.json()
        
        assert response.status_code == 404
        assert data.get("detail").lower() == "institution not found"
        
    def test_if_institution_detail_return_client_error_without_an_uuid_id(self , client : TestClient):
        response = client.get(url + "teste")
        loc = get_loc(response)
        
        assert response.status_code == 422
        assert "institution_id" in loc and "path" in loc


class TestDeleteInstitutionRoute:
    def test_delete_institution(self , client : TestClient , institution_model : Institution , session):
        response = client.delete(url + institution_model.id.__str__())
        
        assert response.status_code == 204
        assert InstitutionRepository(session).exists_by(id=institution_model.id) is False
    
    def test_if_delete_institution_raise_not_found(self , client : TestClient):
        response = client.delete(url + uuid4().__str__())
        data = response.json()
        
        assert response.status_code == 404
        assert data.get("detail").lower() == "institution not found"
        
    def test_if_delete_institution_return_client_error_without_an_uuid_id(self , client : TestClient):
        response = client.delete(url + "teste")
        loc = get_loc(response)
        
        assert response.status_code == 422
        assert "institution_id" in loc and "path" in loc
        

class TestUpdateInstitutionRoute:
    def test_updated_institution(self , client : TestClient , institution_model : Institution , session):
        new_name = "teste"
        response = client.patch(url + institution_model.id.__str__(),json={"name" : new_name})
        repository = InstitutionRepository(session)
        instance = repository.get_by_id(institution_model.id)
        
        assert response.status_code == 200
        assert instance.name == new_name
        
    @pytest.mark.parametrize("values" , [{"acronym" : "teste"},{"name" : "test"},{"name":"teste","acronym":"teste"}])
    def test_updated_with_other_fields(self,client : TestClient , institution_model : Institution , values: dict):
        response = client.patch(url + institution_model.id.__str__(),json=values)
        data = response.json()
        
        assert response.status_code == 200
        
        if values.get("name"):
            assert data["name"] == values["name"]
            
        if values.get("acronym"):
            assert data["acronym"] == values["acronym"]      
    
    def test_updated_with_register_data(self ,client : TestClient , institution_model : Institution , session) :
        repository = InstitutionRepository(session)
        first_institution_data = {"name" :"test_1" , "acronym" : "t1"}
        second_institution_data = {"name" : "test_2" , "acronym" : "t2"}
        
        repository.create(Institution(**first_institution_data))
        second_institution = repository.create(Institution(**second_institution_data))
        
        session.commit()
        
        response = client.patch(
            url + str(second_institution.id),
            json={"name" : "test_1"}
        )
        
        assert response.status_code == 409
        
        response = client.patch(
            url + str(second_institution.id),
            json={"acronym" : "t1"}
        )
        
        assert response.status_code == 409
        
        
        
        
          
        
        
    def test_if_update_institution_raise_not_found(self , client : TestClient , institution_model : Institution):
        new_name = "teste"
        response = client.patch(url + str(uuid4()),json={"name" : new_name})
        
        assert response.status_code == 404
        
    def test_if_update_institution_return_client_error_without_an_uuid_id(self , client : TestClient):
        response = client.patch(url + "teste")
        loc = get_loc(response)
        
        assert response.status_code == 422
        assert "institution_id" in loc and "path" in loc