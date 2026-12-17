from decimal import Decimal
from django.conf import settings
from django.db import models
from apps.core.models import TimeStampedModel


class Cart(TimeStampedModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="cart")
    coupon = models.ForeignKey("discounts.Coupon", on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        db_table = "carts"

    @property
    def subtotal(self) -> Decimal:
        return sum((item.line_total for item in self.items.all()), Decimal("0.00"))

    @property
    def discount_amount(self) -> Decimal:
        if not self.coupon:
            return Decimal("0.00")
        valid, _ = self.coupon.is_currently_valid(self.subtotal)
        return self.coupon.calculate_discount(self.subtotal) if valid else Decimal("0.00")

    @property
    def tax_amount(self) -> Decimal:
        taxable = max(Decimal("0.00"), self.subtotal - self.discount_amount)
        return (taxable * Decimal("0.12")).quantize(Decimal("0.01"))

    @property
    def shipping_amount(self) -> Decimal:
        if self.subtotal == 0 or self.subtotal >= Decimal("1999.00"):
            return Decimal("0.00")
        return Decimal("99.00")

    @property
    def total(self) -> Decimal:
        return max(Decimal("0.00"), self.subtotal - self.discount_amount + self.tax_amount + self.shipping_amount)


class CartItem(TimeStampedModel):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    variant = models.ForeignKey("products.ProductVariant", on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = "cart_items"
        unique_together = ("cart", "variant")

    @property
    def unit_price(self) -> Decimal:
        return self.variant.effective_price

    @property
    def line_total(self) -> Decimal:
        return (self.unit_price * Decimal(self.quantity)).quantize(Decimal("0.01"))
