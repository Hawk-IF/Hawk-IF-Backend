import pytest

from api.account.groups import SystemGroups
from api.account.tests.factories import UserFactory , GroupFactory

from api.core.tests.utils import login_client

class VerifyViewPermission:
    url : str
    detail_url : str
    
    allowed_groups : list[SystemGroups]
    not_allowed_groups : list[SystemGroups]
    
    def verify_permission_client_req(self):
        pass
    
    def test_view_with_incorrect_group(self , client):
        for group in self.not_allowed_groups:
            user = UserFactory(GroupFactory(name=group.value))
            login_client(client,user.email)
            response = self.verify_permission_client_req()
            
            assert response.status_code == 401
            