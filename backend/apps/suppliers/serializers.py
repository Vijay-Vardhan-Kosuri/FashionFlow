from rest_framework import serializers
from .models import Supplier, SupplierDocument, SupplierProduct


class SupplierProductSerializer(serializers.ModelSerializer):
    variant_sku = serializers.CharField(source="variant.sku", read_only=True)
    product_name = serializers.CharField(source="variant.product.name", read_only=True)

    class Meta:
        model = SupplierProduct
        fields = "__all__"


class SupplierDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = SupplierDocument
        fields = "__all__"


class SupplierSerializer(serializers.ModelSerializer):
    supplier_products = SupplierProductSerializer(many=True, read_only=True)
    purchase_order_count = serializers.IntegerField(source="purchase_orders.count", read_only=True)

    class Meta:
        model = Supplier
        fields = "__all__"
