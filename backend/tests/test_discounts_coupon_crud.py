import pytest
from datetime import timedelta
from django.utils import timezone

@pytest.mark.django_db
def test_coupon_crud(admin_client):
    res = admin_client.post("/api/v1/discounts/coupons/", {
        "code": "FEST20", "name": "Festive 20%", "discount_type": "percentage", "discount_value": "20.00",
        "valid_from": (timezone.now() - timedelta(days=1)).isoformat(),
        "valid_until": (timezone.now() + timedelta(days=10)).isoformat(),
    }, format="json")
    assert res.status_code == 201
