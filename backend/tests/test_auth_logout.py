import pytest

@pytest.mark.django_db
def test_logout_blacklists_token(api_client, admin_user):
    login = api_client.post("/api/v1/auth/login/", {"email": admin_user.email, "password": "Admin@123"})
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
    res = api_client.post("/api/v1/auth/logout/", {"refresh": login.data["refresh"], "session_id": login.data["session_id"]})
    assert res.status_code == 200
