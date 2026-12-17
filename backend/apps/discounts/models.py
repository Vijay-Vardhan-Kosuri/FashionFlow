from decimal import Decimal
from django.db import models
from django.utils import timezone
from apps.core.models import TimeStampedModel


class Coupon(TimeStampedModel):
    DISCOUNT_TYPES = [
        ("percentage", "Percentage"),
        ("fixed", "Fixed Amount"),
    ]

    code = models.CharField(max_length=40, unique=True, db_index=True)
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True, default="")
    discount_type = models.CharField(max_length=20, choices=DISCOUNT_TYPES, default="percentage")
    discount_value = models.DecimalField(max_digits=12, decimal_places=2)
    min_purchase = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    max_discount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    usage_limit = models.PositiveIntegerField(null=True, blank=True)
    used_count = models.PositiveIntegerField(default=0)
    valid_from = models.DateTimeField()
    valid_until = models.DateTimeField()
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "coupons"
        ordering = ["-created_at"]

    def is_currently_valid(self, order_amount: Decimal = Decimal("0.00")) -> tuple[bool, str]:
        now = timezone.now()
        if not self.is_active:
            return False, "Coupon is inactive."
        if now < self.valid_from:
            return False, "Coupon is not yet active."
        if now > self.valid_until:
            return False, "Coupon has expired."
        if self.usage_limit is not None and self.used_count >= self.usage_limit:
            return False, "Coupon usage limit reached."
        if order_amount < self.min_purchase:
            return False, f"Minimum purchase of {self.min_purchase} required."
        return True, "Valid"

    def calculate_discount(self, order_amount: Decimal) -> Decimal:
        order_amount = Decimal(str(order_amount))
        if self.discount_type == "percentage":
            disc = (order_amount * self.discount_value / Decimal("100")).quantize(Decimal("0.01"))
        else:
            disc = self.discount_value
        if self.max_discount is not None:
            disc = min(disc, self.max_discount)
        return min(disc, order_amount)

    def __str__(self):
        return self.code


class Promotion(TimeStampedModel):
    name = models.CharField(max_length=160)
    description = models.TextField(blank=True, default="")
    discount_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("10.00"))
    category = models.ForeignKey(
        "products.ProductCategory", on_delete=models.SET_NULL, null=True, blank=True, related_name="promotions"
    )
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "promotions"
        ordering = ["-start_date"]


class CouponUsage(models.Model):
    coupon = models.ForeignKey(Coupon, on_delete=models.CASCADE, related_name="usages")
    customer = models.ForeignKey("customers.Customer", on_delete=models.SET_NULL, null=True, blank=True)
    order_number = models.CharField(max_length=50, blank=True, default="")
    discount_applied = models.DecimalField(max_digits=12, decimal_places=2)
    used_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "coupon_usage"
        ordering = ["-used_at"]


class PromotionalBanner(TimeStampedModel):
    title = models.CharField(max_length=160)
    subtitle = models.CharField(max_length=255, blank=True, default="")
    cta_label = models.CharField(max_length=60, default="Shop Now")
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "promotional_banners"
        ordering = ["display_order"]
