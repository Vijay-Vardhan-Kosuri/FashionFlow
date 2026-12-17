from decimal import Decimal
from django.conf import settings
from django.db import models
from django.utils.text import slugify
from apps.core.models import SoftDeleteModel, TimeStampedModel


class ProductCategory(TimeStampedModel):
    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    description = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "product_categories"
        ordering = ["display_order", "name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class ProductSubcategory(TimeStampedModel):
    category = models.ForeignKey(ProductCategory, on_delete=models.CASCADE, related_name="subcategories")
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, blank=True)
    description = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "product_subcategories"
        unique_together = ("category", "name")
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"{self.category.name}-{self.name}")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.category.name} / {self.name}"


class Brand(TimeStampedModel):
    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    description = models.TextField(blank=True, default="")
    website = models.URLField(blank=True, default="")
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "brands"
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Collection(TimeStampedModel):
    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    season = models.CharField(max_length=50, blank=True, default="All Season")
    year = models.PositiveIntegerField(default=2026)
    description = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "collections"
        ordering = ["-year", "name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class ProductSize(TimeStampedModel):
    SIZE_TYPE_CHOICES = [
        ("alpha", "Standard Alpha (XS-XXXL)"),
        ("numeric", "Numeric Clothing"),
        ("shoe", "Shoe Size"),
        ("custom", "Custom"),
    ]
    name = models.CharField(max_length=40, unique=True)
    code = models.CharField(max_length=20, unique=True)
    size_type = models.CharField(max_length=20, choices=SIZE_TYPE_CHOICES, default="alpha")
    international_mapping = models.JSONField(default=dict, blank=True)
    measurements = models.CharField(max_length=200, blank=True, default="")
    sort_order = models.PositiveIntegerField(default=0)
    is_available = models.BooleanField(default=True)

    class Meta:
        db_table = "product_sizes"
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name


class ProductColor(TimeStampedModel):
    name = models.CharField(max_length=60, unique=True)
    code = models.CharField(max_length=20, unique=True)
    hex_value = models.CharField(max_length=7, default="#000000")
    category = models.CharField(max_length=50, blank=True, default="Neutral")
    is_available = models.BooleanField(default=True)

    class Meta:
        db_table = "product_colors"
        ordering = ["name"]

    def __str__(self):
        return self.name


class SizeChart(TimeStampedModel):
    name = models.CharField(max_length=120)
    category = models.ForeignKey(ProductCategory, on_delete=models.CASCADE, related_name="size_charts")
    chart_data = models.JSONField(default=list)
    notes = models.TextField(blank=True, default="")

    class Meta:
        db_table = "size_charts"


class Product(SoftDeleteModel):
    GENDER_CHOICES = [
        ("men", "Men"),
        ("women", "Women"),
        ("kids", "Kids"),
        ("unisex", "Unisex"),
    ]
    SEASON_CHOICES = [
        ("spring", "Spring"),
        ("summer", "Summer"),
        ("autumn", "Autumn"),
        ("winter", "Winter"),
        ("all_season", "All Season"),
    ]
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("active", "Active"),
        ("archived", "Archived"),
        ("out_of_stock", "Out of Stock"),
    ]

    name = models.CharField(max_length=200, db_index=True)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    sku = models.CharField(max_length=60, unique=True, db_index=True)
    barcode = models.CharField(max_length=80, blank=True, default="", db_index=True)
    category = models.ForeignKey(ProductCategory, on_delete=models.PROTECT, related_name="products")
    subcategory = models.ForeignKey(
        ProductSubcategory, on_delete=models.SET_NULL, null=True, blank=True, related_name="products"
    )
    brand = models.ForeignKey(Brand, on_delete=models.SET_NULL, null=True, blank=True, related_name="products")
    collection = models.ForeignKey(
        Collection, on_delete=models.SET_NULL, null=True, blank=True, related_name="products"
    )
    description = models.TextField(blank=True, default="")
    fabric = models.CharField(max_length=120, blank=True, default="")
    material_composition = models.CharField(max_length=200, blank=True, default="")
    care_instructions = models.TextField(blank=True, default="")
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES, default="unisex", db_index=True)
    season = models.CharField(max_length=20, choices=SEASON_CHOICES, default="all_season")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft", db_index=True)
    base_price = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    purchase_price = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    wholesale_price = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    retail_price = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("12.00"))
    is_featured = models.BooleanField(default=False)

    class Meta:
        db_table = "products"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["category", "status"]),
            models.Index(fields=["brand", "status"]),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(f"{self.name}-{self.sku}")
            self.slug = base[:220]
        if not self.retail_price:
            self.retail_price = self.base_price
        super().save(*args, **kwargs)

    @property
    def profit_margin(self):
        if not self.retail_price or self.retail_price <= 0:
            return Decimal("0.00")
        margin = ((self.retail_price - self.purchase_price) / self.retail_price) * Decimal("100")
        return margin.quantize(Decimal("0.01"))

    @property
    def markup_percentage(self):
        if not self.purchase_price or self.purchase_price <= 0:
            return Decimal("0.00")
        markup = ((self.retail_price - self.purchase_price) / self.purchase_price) * Decimal("100")
        return markup.quantize(Decimal("0.01"))

    def __str__(self):
        return f"{self.name} ({self.sku})"


class ProductVariant(SoftDeleteModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="variants")
    size = models.ForeignKey(ProductSize, on_delete=models.PROTECT, related_name="variants")
    color = models.ForeignKey(ProductColor, on_delete=models.PROTECT, related_name="variants")
    sku = models.CharField(max_length=80, unique=True, db_index=True)
    barcode = models.CharField(max_length=80, blank=True, default="", db_index=True)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    cost_price = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    discounted_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    stock_quantity = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "product_variants"
        unique_together = ("product", "size", "color")
        ordering = ["product", "size__sort_order", "color__name"]

    @property
    def effective_price(self):
        if self.discounted_price is not None and self.discounted_price > 0:
            return self.discounted_price
        return self.price

    def __str__(self):
        return f"{self.product.name} - {self.size.name} / {self.color.name}"


class ProductImage(TimeStampedModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    image_url = models.URLField(max_length=500, blank=True, default="")
    alt_text = models.CharField(max_length=200, blank=True, default="")
    is_primary = models.BooleanField(default=False)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "product_images"
        ordering = ["-is_primary", "sort_order"]


class ProductAttribute(TimeStampedModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="attributes")
    key = models.CharField(max_length=80)
    value = models.CharField(max_length=255)

    class Meta:
        db_table = "product_attributes"
        unique_together = ("product", "key")


class PriceHistory(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="price_history")
    variant = models.ForeignKey(
        ProductVariant, on_delete=models.SET_NULL, null=True, blank=True, related_name="price_history"
    )
    previous_price = models.DecimalField(max_digits=12, decimal_places=2)
    new_price = models.DecimalField(max_digits=12, decimal_places=2)
    reason = models.CharField(max_length=200, blank=True, default="")
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "price_history"
        ordering = ["-changed_at"]
