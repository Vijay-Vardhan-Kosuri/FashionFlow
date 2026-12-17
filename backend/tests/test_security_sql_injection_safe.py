import pytest

@pytest.mark.django_db
def test_search_param_resists_sql_injection(admin_client, catalog):
    res = admin_client.get("/api/v1/products/?search=' OR '1'='1")
    assert res.status_code == 200
    assert res.data["count"] == 0
