from django.conf import settings
from django.db import models
from apps.core.models import TimeStampedModel


class Customer(TimeStampedModel):
    SEGMENT_CHOICES = [
        ("new", "New"),
        ("regular", "Regular"),
        ("vip", "VIP"),
        ("wholesale", "Wholesale"),
        ("at_risk", "At Risk"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="customer_profile"
    )
    full_name = models.CharField(max_length=150, db_index=True)
    email = models.EmailField(unique=True, db_index=True)
    phone = models.CharField(max_length=30, blank=True, default="")
    segment = models.CharField(max_length=20, choices=SEGMENT_CHOICES, default="new", db_index=True)
    loyalty_points = models.PositiveIntegerField(default=0)
    total_spent = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    total_orders = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True, default="")

    class Meta:
        db_table = "customers"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.full_name} ({self.email})"


class CustomerAddress(TimeStampedModel):
    ADDRESS_TYPES = [
        ("shipping", "Shipping"),
        ("billing", "Billing"),
    ]
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="addresses")
    address_type = models.CharField(max_length=20, choices=ADDRESS_TYPES, default="shipping")
    label = models.CharField(max_length=60, default="Home")
    line1 = models.CharField(max_length=200)
    line2 = models.CharField(max_length=200, blank=True, default="")
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=100, default="India")
    is_default = models.BooleanField(default=False)

    class Meta:
        db_table = "customer_addresses"


class LoyaltyPointTransaction(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="loyalty_transactions")
    points = models.IntegerField()
    reason = models.CharField(max_length=200)
    reference_id = models.CharField(max_length=80, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "loyalty_points"
        ordering = ["-created_at"]
