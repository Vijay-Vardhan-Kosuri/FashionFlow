import pytest

@pytest.mark.django_db
def test_token_refresh_returns_new_access(api_client, admin_user):
    login = api_client.post("/api/v1/auth/login/", {"email": admin_user.email, "password": "Admin@123"})
    res = api_client.post("/api/v1/auth/token/refresh/", {"refresh": login.data["refresh"]})
    assert res.status_code == 200
    assert "access" in res.data
