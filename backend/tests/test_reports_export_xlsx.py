import pytest

@pytest.mark.django_db
def test_report_export_xlsx(admin_client, catalog):
    res = admin_client.get("/api/v1/reports/export/products/?export_format=xlsx")
    assert res.status_code == 200 and "spreadsheetml" in res["Content-Type"]
