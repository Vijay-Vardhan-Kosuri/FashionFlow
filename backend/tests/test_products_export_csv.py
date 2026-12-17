import pytest

@pytest.mark.django_db
def test_products_export_csv(admin_client, catalog):
    res = admin_client.get("/api/v1/products/export-csv/")
    assert res.status_code == 200
    assert "text/csv" in res["Content-Type"]
    assert b"OX-001" in res.content
