import pytest

from api.account.tests.factories import UserFactory , GroupFactory

from api.core.tests.mixins import VerifyLoginRequireMixin
from api.core.tests.utils import login_client

class TestMyGroupsListView(
    VerifyLoginRequireMixin
):
    
    url = "/account/me/groups"
    
    def get_user(self):
        return UserFactory(
            groups=[GroupFactory(),GroupFactory(),GroupFactory()]
        )
    
    def test_list_user_groups(self , client):
        user = self.get_user()
        login_client(client,user.email)
        
        response = client.get(self.url)
        data = response.json()
        data_groups = []
        
        assert response.status_code == 200
        assert len(data) == 3
        
        for group in data:
            data_groups.append(group.get("name"))
        
        for group in user.groups:
            if group.name not in data_groups:
                assert False
                

class TestMyInfosView(
    VerifyLoginRequireMixin
):
    
    url = "/account/me/"
    
    def test_if_all_infos_are_correct(self , client):
        user = self.get_user()
        login_client(client , user.email)
        response = client.get(self.url)
        data = response.json()
        attrs = [
           "name","email","registration","photo_url" 
        ]
        
        assert response.status_code == 200
        
        for key in attrs:
            assert getattr(user,key) == data.get(key)
        

class TestRegisterVisitView:
    
    url = "account/register/"
    
    def test_if_user_is_created(self , client):
        pass
    
    def test_if_user_is_logged(self , client):
        pass