import pytest

@pytest.mark.django_db
def test_adjust_loyalty_points(admin_client):
    c = admin_client.post("/api/v1/customers/", {"full_name": "P", "email": "p@test.local"}, format="json")
    res = admin_client.post(f"/api/v1/customers/{c.data['id']}/adjust-points/", {"points": 120, "reason": "Promo"}, format="json")
    assert res.status_code == 200 and res.data["customer"]["loyalty_points"] == 120
