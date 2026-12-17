from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import SupplierDocumentViewSet, SupplierProductViewSet, SupplierViewSet

router = DefaultRouter()
router.register("products", SupplierProductViewSet, basename="supplier-product")
router.register("documents", SupplierDocumentViewSet, basename="supplier-document")
router.register("", SupplierViewSet, basename="supplier")

urlpatterns = [
    path("", include(router.urls)),
]
