import pytest

@pytest.mark.django_db
def test_dashboard_overview_returns_real_metrics(admin_client, catalog):
    res = admin_client.get("/api/v1/analytics/dashboard/")
    assert res.status_code == 200
    assert res.data["kpis"]["total_products"] == 1
    assert res.data["kpis"]["total_variants"] == 2
