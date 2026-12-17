import pytest
from apps.products.models import PriceHistory

@pytest.mark.django_db
def test_price_update_records_history(admin_client, catalog):
    pid = catalog["product"].id
    admin_client.patch(f"/api/v1/products/{pid}/", {"retail_price": "1999.00"}, format="json")
    assert PriceHistory.objects.filter(product_id=pid).count() == 1
