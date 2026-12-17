import pytest
from datetime import timedelta
from django.utils import timezone
from apps.discounts.models import Coupon

@pytest.mark.django_db
def test_expired_coupon_rejected(customer_client):
    Coupon.objects.create(
        code="OLD10", name="Expired", discount_value=10,
        valid_from=timezone.now() - timedelta(days=10), valid_until=timezone.now() - timedelta(days=1),
    )
    res = customer_client.post("/api/v1/discounts/coupons/validate/", {"code": "OLD10", "order_amount": "1000"}, format="json")
    assert res.status_code == 200 and res.data["valid"] is False
