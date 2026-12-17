import pytest

@pytest.mark.django_db
def test_supplier_document_create(admin_client, supplier):
    res = admin_client.post("/api/v1/suppliers/documents/", {
        "supplier": supplier.id, "title": "2026 Contract", "document_type": "contract",
    }, format="json")
    assert res.status_code == 201
