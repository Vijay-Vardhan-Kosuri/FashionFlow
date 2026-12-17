import pytest

@pytest.mark.django_db
def test_colors_crud(admin_client):
    res = admin_client.post("/api/v1/products/colors/", {"name": "Navy", "code": "NVY", "hex_value": "#1E3A8A"}, format="json")
    assert res.status_code == 201
    assert admin_client.get("/api/v1/products/colors/").status_code == 200
