import pytest

@pytest.mark.django_db
def test_reports_list_endpoint(admin_client):
    res = admin_client.get("/api/v1/reports/")
    assert res.status_code == 200 and len(res.data) >= 6
