import pytest

from api.account.tests.factories import UserFactory 
from api.account.security import valid_token

class TestLoginAnyUser:
    
    url = "token/login-any-user"
    
    def test_verify_access_token_return(self , client):
        user = UserFactory()
        req = client.post(
            self.url,
            json={"email": user.email},
        )
        data = req.json()
        cookies = req.cookies
        user_name = data.get("name")
        
        assert req.status_code == 200
        assert user_name == user.name
        assert cookies.get("access_token")
        assert cookies.get("refresh_token")
        
    def test_valid_access_token_returned(self , client):
        user = UserFactory()
        
        req = client.post(
            self.url,
            json={"email": user.email},
        )
        
        access_token = req.cookies.get("access_token")
        data = valid_token(access_token)
        
        assert user.id.__str__() == data.get("sub")
        
class TestLogoutView:
    
    url = "token/logout/"
    
    def test_if_tokens_are_exclude(self , client):
        user = UserFactory()
        response = client.post(
            "token/login-any-user/",
            json={"email" : user.email}
        )
        cookies = response.cookies
        assert response.status_code == 200
        assert cookies.get("access_token") and cookies.get("refresh_token")
        
        new_response = client.post(
            self.url,
        )
        cookies = new_response.cookies
        assert new_response.status_code == 204
        assert cookies.get("access_token") is None and cookies.get("refresh_token") is None
        
    
    def test_logout_without_cookies(self , client):
        response = client.post(
            self.url,
        )
        assert response.status_code == 401
        
    
class TestVerifyAccessTokenView:
    url = "token/verify/"
    
    def test_verify_access_token_with_a_valid_token(self , client):
        user = UserFactory()
        client.post(
            "token/login-any-user/",
            json={"email" : user.email}
        )
        
        response = client.post(
           self.url, 
        )
        
        assert response.status_code == 204

class TestRefreshAccessTokenView:
    
    url = "token/refresh/"
    
    def test_get_a_new_access_token(self , client):
        user = UserFactory()
        response = client.post(
            "token/login-any-user/",
            json={"email" : user.email}
        )
        
        cookies = response.cookies
        access_token = cookies.get("access_token")
        
        new_response = client.post(
            self.url
        )
        
        cookies = new_response.cookies
        new_access_token = cookies.get("access_token")
        
        assert new_response.status_code == 204
        assert new_access_token != access_token
        
        