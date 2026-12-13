import pytest

from api.account.groups import SystemGroups
from api.account.tests.factories import UserFactory , GroupFactory

from api.core.tests.utils import login_client

class VerifyViewPermission:
    url : str
    detail_url : str
    
    allowed_groups : list[SystemGroups]
    not_allowed_groups : list[SystemGroups]
    
    def verify_permission_client_req(self, client):
        raise NotImplementedError

    def get_user_with_group(self, group: SystemGroups):
        return UserFactory(
            groups=[GroupFactory(name=group.value)]
        )

    def test_view_with_anonymous_user(self, client):
        response = self.verify_permission_client_req(client)

        assert response.status_code == 401

    def test_view_with_incorrect_group(self, client):
        for group in self.not_allowed_groups:
            user = self.get_user_with_group(group)

            login_client(client, user.email)

            response = self.verify_permission_client_req(client)

            assert response.status_code == 403

    def test_view_with_correct_group(self, client):
        for group in self.allowed_groups:
            user = self.get_user_with_group(group)

            login_client(client, user.email)

            response = self.verify_permission_client_req(client)

            assert response.status_code < 400
            
class VerifyLoginRequireMixin:
    
    def get_user(self):
        return UserFactory()
    
    def get_url(self):
        return self.url
    
    def realize_req(self , client , url):
        return client.get(url)
    
    def test_view_with_anonymous_user(self , client):
        user = self.get_user()
        
        response = self.realize_req(client , self.get_url())
        
        assert response.status_code == 401
            
    def test_view_with_login_user(self , client):
        user = self.get_user()
        
        login_client(client, user.email)
        
        response = self.realize_req(client,self.get_url())
        
        assert response.status_code < 400