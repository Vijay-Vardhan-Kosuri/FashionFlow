import pytest

@pytest.mark.django_db
def test_export_procurement_csv(admin_client, catalog):
    res = admin_client.get("/api/v1/reports/export/procurement/?export_format=csv")
    assert res.status_code == 200
    assert "text/csv" in res["Content-Type"]
