import pytest

@pytest.mark.django_db
def test_sessions_and_login_history(api_client, admin_user):
    login = api_client.post("/api/v1/auth/login/", {"email": admin_user.email, "password": "Admin@123"})
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
    assert api_client.get("/api/v1/auth/login-history/").status_code == 200
    sessions = api_client.get("/api/v1/auth/sessions/")
    assert sessions.status_code == 200
    sid = sessions.data["results"][0]["id"]
    rev = api_client.post(f"/api/v1/auth/sessions/{sid}/revoke/")
    assert rev.status_code == 200
