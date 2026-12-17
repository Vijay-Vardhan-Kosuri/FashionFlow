import pytest

@pytest.mark.django_db
def test_report_export_pdf(admin_client, catalog):
    res = admin_client.get("/api/v1/reports/export/orders/?export_format=pdf")
    assert res.status_code == 200 and "application/pdf" in res["Content-Type"]
