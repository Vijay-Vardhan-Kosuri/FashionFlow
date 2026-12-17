from rest_framework import serializers
from .models import (
    Brand,
    Collection,
    PriceHistory,
    Product,
    ProductAttribute,
    ProductCategory,
    ProductColor,
    ProductImage,
    ProductSize,
    ProductSubcategory,
    ProductVariant,
    SizeChart,
)


class ProductCategorySerializer(serializers.ModelSerializer):
    product_count = serializers.IntegerField(source="products.count", read_only=True)

    class Meta:
        model = ProductCategory
        fields = "__all__"


class ProductSubcategorySerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = ProductSubcategory
        fields = "__all__"


class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = "__all__"


class CollectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Collection
        fields = "__all__"


class ProductSizeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductSize
        fields = "__all__"


class ProductColorSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductColor
        fields = "__all__"


class SizeChartSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = SizeChart
        fields = "__all__"


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = "__all__"


class ProductAttributeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductAttribute
        fields = "__all__"


class ProductVariantSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    size_name = serializers.CharField(source="size.name", read_only=True)
    size_code = serializers.CharField(source="size.code", read_only=True)
    color_name = serializers.CharField(source="color.name", read_only=True)
    color_hex = serializers.CharField(source="color.hex_value", read_only=True)
    effective_price = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = ProductVariant
        fields = [
            "id",
            "product",
            "product_name",
            "size",
            "size_name",
            "size_code",
            "color",
            "color_name",
            "color_hex",
            "sku",
            "barcode",
            "price",
            "cost_price",
            "discounted_price",
            "effective_price",
            "stock_quantity",
            "is_active",
            "created_at",
            "updated_at",
        ]


class PriceHistorySerializer(serializers.ModelSerializer):
    changed_by_email = serializers.EmailField(source="changed_by.email", read_only=True, default=None)
    product_name = serializers.CharField(source="product.name", read_only=True)

    class Meta:
        model = PriceHistory
        fields = "__all__"


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    subcategory_name = serializers.CharField(source="subcategory.name", read_only=True, default=None)
    brand_name = serializers.CharField(source="brand.name", read_only=True, default=None)
    collection_name = serializers.CharField(source="collection.name", read_only=True, default=None)
    variants = ProductVariantSerializer(many=True, read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    attributes = ProductAttributeSerializer(many=True, read_only=True)
    profit_margin = serializers.DecimalField(max_digits=6, decimal_places=2, read_only=True)
    markup_percentage = serializers.DecimalField(max_digits=6, decimal_places=2, read_only=True)
    total_stock = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "slug",
            "sku",
            "barcode",
            "category",
            "category_name",
            "subcategory",
            "subcategory_name",
            "brand",
            "brand_name",
            "collection",
            "collection_name",
            "description",
            "fabric",
            "material_composition",
            "care_instructions",
            "gender",
            "season",
            "status",
            "base_price",
            "purchase_price",
            "wholesale_price",
            "retail_price",
            "tax_rate",
            "is_featured",
            "profit_margin",
            "markup_percentage",
            "total_stock",
            "variants",
            "images",
            "attributes",
            "created_at",
            "updated_at",
        ]

    def get_total_stock(self, obj):
        return sum(v.stock_quantity for v in obj.variants.all())
