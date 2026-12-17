import pytest

@pytest.mark.django_db
def test_login_returns_jwt_pair(api_client, admin_user):
    res = api_client.post("/api/v1/auth/login/", {"email": admin_user.email, "password": "Admin@123"})
    assert res.status_code == 200
    assert "access" in res.data and "refresh" in res.data
    assert res.data["user"]["is_superuser"] is True
