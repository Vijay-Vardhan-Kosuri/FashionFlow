import pytest

@pytest.mark.django_db
def test_transfer_reject_and_cancel(admin_client, warehouses, catalog):
    w1, w2 = warehouses
    tr = admin_client.post("/api/v1/inventory/transfers/", {
        "source_warehouse": w1.id, "destination_warehouse": w2.id, "variant": catalog["variants"][0].id, "quantity": 5,
    }, format="json")
    assert admin_client.post(f"/api/v1/inventory/transfers/{tr.data['id']}/reject/").data["status"] == "rejected"
