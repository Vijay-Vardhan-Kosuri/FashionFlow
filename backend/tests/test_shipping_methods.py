import pytest

@pytest.mark.django_db
def test_shipping_method_crud(admin_client):
    res = admin_client.post("/api/v1/shipping/methods/", {"name": "Express", "code": "EXP1", "carrier": "DHL", "cost": "199.00"}, format="json")
    assert res.status_code == 201
