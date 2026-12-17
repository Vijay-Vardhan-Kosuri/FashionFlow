import pytest

@pytest.mark.django_db
def test_invalid_jwt_token_rejected(api_client):
    api_client.credentials(HTTP_AUTHORIZATION="Bearer invalid.jwt.token")
    assert api_client.get("/api/v1/auth/me/").status_code == 401
