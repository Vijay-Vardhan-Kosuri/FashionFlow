import csv
import io
from django.http import HttpResponse
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.response import Response
from apps.audit.services import log_audit
from apps.core.utils import generate_code
from apps.rbac.permissions import HasRBACPermission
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
from .serializers import (
    BrandSerializer,
    CollectionSerializer,
    PriceHistorySerializer,
    ProductAttributeSerializer,
    ProductCategorySerializer,
    ProductColorSerializer,
    ProductImageSerializer,
    ProductSerializer,
    ProductSizeSerializer,
    ProductSubcategorySerializer,
    ProductVariantSerializer,
    SizeChartSerializer,
)


class _CatalogBaseViewSet(viewsets.ModelViewSet):
    permission_classes = [HasRBACPermission]
    action_permissions = {
        "list": "products.view",
        "retrieve": "products.view",
        "create": "products.create",
        "update": "products.update",
        "partial_update": "products.update",
        "destroy": "products.delete",
    }


class ProductCategoryViewSet(_CatalogBaseViewSet):
    queryset = ProductCategory.objects.all()
    serializer_class = ProductCategorySerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ["is_active"]
    search_fields = ["name", "slug"]
    pagination_class = None


class ProductSubcategoryViewSet(_CatalogBaseViewSet):
    queryset = ProductSubcategory.objects.select_related("category").all()
    serializer_class = ProductSubcategorySerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ["category", "is_active"]
    search_fields = ["name"]
    pagination_class = None


class BrandViewSet(_CatalogBaseViewSet):
    queryset = Brand.objects.all()
    serializer_class = BrandSerializer
    search_fields = ["name"]
    pagination_class = None


class CollectionViewSet(_CatalogBaseViewSet):
    queryset = Collection.objects.all()
    serializer_class = CollectionSerializer
    search_fields = ["name", "season"]
    pagination_class = None


class ProductSizeViewSet(_CatalogBaseViewSet):
    queryset = ProductSize.objects.all()
    serializer_class = ProductSizeSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ["size_type", "is_available"]
    search_fields = ["name", "code"]
    pagination_class = None


class ProductColorViewSet(_CatalogBaseViewSet):
    queryset = ProductColor.objects.all()
    serializer_class = ProductColorSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ["category", "is_available"]
    search_fields = ["name", "code", "hex_value"]
    pagination_class = None


class SizeChartViewSet(_CatalogBaseViewSet):
    queryset = SizeChart.objects.select_related("category").all()
    serializer_class = SizeChartSerializer
    filterset_fields = ["category"]


class ProductImageViewSet(_CatalogBaseViewSet):
    queryset = ProductImage.objects.all()
    serializer_class = ProductImageSerializer
    filterset_fields = ["product", "is_primary"]


class ProductAttributeViewSet(_CatalogBaseViewSet):
    queryset = ProductAttribute.objects.all()
    serializer_class = ProductAttributeSerializer
    filterset_fields = ["product"]


class PriceHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = PriceHistory.objects.select_related("product", "variant", "changed_by").all()
    serializer_class = PriceHistorySerializer
    permission_classes = [HasRBACPermission]
    required_permission = "products.view"
    filterset_fields = ["product", "variant"]


class ProductVariantViewSet(_CatalogBaseViewSet):
    queryset = ProductVariant.objects.select_related("product", "size", "color").all()
    serializer_class = ProductVariantSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["product", "size", "color", "is_active"]
    search_fields = ["sku", "barcode", "product__name"]
    ordering_fields = ["price", "stock_quantity", "created_at"]

    def perform_update(self, serializer):
        old_price = serializer.instance.price
        variant = serializer.save()
        if old_price != variant.price:
            PriceHistory.objects.create(
                product=variant.product,
                variant=variant,
                previous_price=old_price,
                new_price=variant.price,
                reason="Variant price updated",
                changed_by=self.request.user,
            )


class ProductViewSet(_CatalogBaseViewSet):
    queryset = (
        Product.objects.select_related("category", "subcategory", "brand", "collection")
        .prefetch_related("variants__size", "variants__color", "images", "attributes")
        .all()
    )
    serializer_class = ProductSerializer
    action_permissions = {
        "list": "products.view",
        "retrieve": "products.view",
        "create": "products.create",
        "update": "products.update",
        "partial_update": "products.update",
        "destroy": "products.delete",
        "publish": "products.update",
        "archive": "products.delete",
        "export_csv": "products.export",
        "bulk_import": "products.import",
    }
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["category", "subcategory", "brand", "collection", "gender", "season", "status", "is_featured"]
    search_fields = ["name", "sku", "barcode", "description", "fabric"]
    ordering_fields = ["name", "retail_price", "base_price", "created_at"]

    def perform_create(self, serializer):
        sku = serializer.validated_data.get("sku") or generate_code("FF", 6)
        barcode = serializer.validated_data.get("barcode") or generate_code("BC", 10)
        product = serializer.save(sku=sku, barcode=barcode)
        log_audit(
            action="create",
            module="products",
            user=self.request.user,
            record_type="Product",
            record_id=product.id,
            description=f"Created product {product.name} ({product.sku})",
            new_value={"name": product.name, "sku": product.sku, "retail_price": str(product.retail_price)},
            request=self.request,
        )

    def perform_update(self, serializer):
        old_price = serializer.instance.retail_price
        product = serializer.save()
        if old_price != product.retail_price:
            PriceHistory.objects.create(
                product=product,
                previous_price=old_price,
                new_price=product.retail_price,
                reason="Product retail price updated",
                changed_by=self.request.user,
            )
        log_audit(
            action="update",
            module="products",
            user=self.request.user,
            record_type="Product",
            record_id=product.id,
            description=f"Updated product {product.name}",
            previous_value={"retail_price": str(old_price)},
            new_value={"retail_price": str(product.retail_price)},
            request=self.request,
        )

    @action(detail=True, methods=["post"])
    def publish(self, request, pk=None):
        product = self.get_object()
        product.status = "active"
        product.save(update_fields=["status", "updated_at"])
        return Response(ProductSerializer(product).data)

    @action(detail=True, methods=["post"])
    def archive(self, request, pk=None):
        product = self.get_object()
        product.status = "archived"
        product.save(update_fields=["status", "updated_at"])
        return Response(ProductSerializer(product).data)

    @action(detail=False, methods=["get"], url_path="export-csv")
    def export_csv(self, request):
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="fashionflow_products.csv"'
        writer = csv.writer(response)
        writer.writerow(["SKU", "Name", "Category", "Brand", "Gender", "Season", "Status", "Retail Price", "Purchase Price", "Total Stock"])
        for p in self.filter_queryset(self.get_queryset()):
            writer.writerow([
                p.sku,
                p.name,
                p.category.name if p.category else "",
                p.brand.name if p.brand else "",
                p.gender,
                p.season,
                p.status,
                p.retail_price,
                p.purchase_price,
                sum(v.stock_quantity for v in p.variants.all()),
            ])
        return response

    @action(detail=False, methods=["post"], url_path="bulk-import")
    def bulk_import(self, request):
        file_obj = request.FILES.get("file")
        if not file_obj:
            return Response({"error": True, "message": "CSV file is required."}, status=status.HTTP_400_BAD_REQUEST)
        decoded = file_obj.read().decode("utf-8")
        reader = csv.DictReader(io.StringIO(decoded))
        created_count = 0
        errors = []
        for idx, row in enumerate(reader, start=2):
            cat_name = (row.get("category") or "Casual Wear").strip()
            category, _ = ProductCategory.objects.get_or_create(name=cat_name)
            try:
                Product.objects.create(
                    name=row["name"].strip(),
                    sku=row.get("sku") or generate_code("FF", 6),
                    category=category,
                    gender=(row.get("gender") or "unisex").strip(),
                    season=(row.get("season") or "all_season").strip(),
                    status=(row.get("status") or "draft").strip(),
                    base_price=row.get("retail_price") or "0.00",
                    retail_price=row.get("retail_price") or "0.00",
                    purchase_price=row.get("purchase_price") or "0.00",
                )
                created_count += 1
            except Exception as exc:
                errors.append({"row": idx, "error": str(exc)})
        return Response({"created": created_count, "errors": errors})
