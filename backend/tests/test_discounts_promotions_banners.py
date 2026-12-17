import pytest
from datetime import timedelta
from django.utils import timezone

@pytest.mark.django_db
def test_promotions_and_banners(admin_client, catalog):
    pr = admin_client.post("/api/v1/discounts/promotions/", {
        "name": "Winter Sale", "discount_percentage": "15.00", "category": catalog["category"].id,
        "start_date": timezone.now().isoformat(), "end_date": (timezone.now() + timedelta(days=7)).isoformat(),
    }, format="json")
    assert pr.status_code == 201
    bn = admin_client.post("/api/v1/discounts/banners/", {"title": "New Arrivals"}, format="json")
    assert bn.status_code == 201
