from django.conf import settings
from django.db import models
from apps.core.models import TimeStampedModel


class Supplier(TimeStampedModel):
    STATUS_CHOICES = [
        ("active", "Active"),
        ("inactive", "Inactive"),
        ("blacklisted", "Blacklisted"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="supplier_profile"
    )
    name = models.CharField(max_length=160, db_index=True)
    code = models.CharField(max_length=30, unique=True, db_index=True)
    contact_person = models.CharField(max_length=120, blank=True, default="")
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True, default="")
    address = models.TextField(blank=True, default="")
    city = models.CharField(max_length=100, blank=True, default="")
    state = models.CharField(max_length=100, blank=True, default="")
    country = models.CharField(max_length=100, default="India")
    tax_id = models.CharField(max_length=60, blank=True, default="")
    payment_terms = models.CharField(max_length=80, default="Net 30")
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=4.0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active")
    notes = models.TextField(blank=True, default="")

    class Meta:
        db_table = "suppliers"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.code})"


class SupplierProduct(TimeStampedModel):
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name="supplier_products")
    variant = models.ForeignKey("products.ProductVariant", on_delete=models.CASCADE, related_name="supplier_offers")
    supplier_sku = models.CharField(max_length=60, blank=True, default="")
    unit_cost = models.DecimalField(max_digits=12, decimal_places=2)
    min_order_qty = models.PositiveIntegerField(default=10)
    lead_time_days = models.PositiveIntegerField(default=7)

    class Meta:
        db_table = "supplier_products"
        unique_together = ("supplier", "variant")


class SupplierDocument(TimeStampedModel):
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name="documents")
    title = models.CharField(max_length=150)
    document_type = models.CharField(max_length=60, default="contract")
    file_url = models.URLField(max_length=500, blank=True, default="")

    class Meta:
        db_table = "supplier_documents"
