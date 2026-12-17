import pytest
from django.core.files.uploadedfile import SimpleUploadedFile

@pytest.mark.django_db
def test_products_bulk_import(admin_client, catalog):
    csv_data = b"name,sku,category,retail_price,purchase_price\nSilk Scarf,SCF-01,Accessories,999,400\n"
    f = SimpleUploadedFile("items.csv", csv_data, content_type="text/csv")
    res = admin_client.post("/api/v1/products/bulk-import/", {"file": f}, format="multipart")
    assert res.status_code == 200 and res.data["created"] == 1
