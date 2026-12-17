import pytest

@pytest.mark.django_db
def test_openapi_schema_accessible(api_client):
    res = api_client.get("/api/schema/")
    assert res.status_code == 200
