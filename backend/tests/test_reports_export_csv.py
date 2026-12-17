import pytest

@pytest.mark.django_db
def test_report_export_csv(admin_client, catalog):
    res = admin_client.get("/api/v1/reports/export/inventory/?export_format=csv")
    assert res.status_code == 200 and "text/csv" in res["Content-Type"]
