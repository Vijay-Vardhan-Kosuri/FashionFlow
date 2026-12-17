from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets
from rest_framework.filters import OrderingFilter, SearchFilter
from apps.rbac.permissions import HasRBACPermission
from .models import Supplier, SupplierDocument, SupplierProduct
from .serializers import SupplierDocumentSerializer, SupplierProductSerializer, SupplierSerializer


class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.prefetch_related("supplier_products__variant__product").all()
    serializer_class = SupplierSerializer
    permission_classes = [HasRBACPermission]
    action_permissions = {
        "list": "suppliers.view",
        "retrieve": "suppliers.view",
        "create": "suppliers.manage",
        "update": "suppliers.manage",
        "partial_update": "suppliers.manage",
        "destroy": "suppliers.manage",
    }
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["status", "city", "country"]
    search_fields = ["name", "code", "email", "contact_person"]
    ordering_fields = ["name", "rating", "created_at"]


class SupplierProductViewSet(viewsets.ModelViewSet):
    queryset = SupplierProduct.objects.select_related("supplier", "variant__product").all()
    serializer_class = SupplierProductSerializer
    permission_classes = [HasRBACPermission]
    action_permissions = {
        "list": "suppliers.view",
        "retrieve": "suppliers.view",
        "create": "suppliers.manage",
        "update": "suppliers.manage",
        "partial_update": "suppliers.manage",
        "destroy": "suppliers.manage",
    }
    filterset_fields = ["supplier", "variant"]


class SupplierDocumentViewSet(viewsets.ModelViewSet):
    queryset = SupplierDocument.objects.select_related("supplier").all()
    serializer_class = SupplierDocumentSerializer
    permission_classes = [HasRBACPermission]
    required_permission = "suppliers.manage"
    filterset_fields = ["supplier", "document_type"]
