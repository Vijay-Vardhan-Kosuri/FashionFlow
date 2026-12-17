from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import (
    InventoryAdjustView,
    InventoryMovementViewSet,
    InventoryViewSet,
    StockTransferViewSet,
)

router = DefaultRouter()
router.register("movements", InventoryMovementViewSet, basename="inventory-movement")
router.register("transfers", StockTransferViewSet, basename="stock-transfer")
router.register("", InventoryViewSet, basename="inventory")

urlpatterns = [
    path("adjust/", InventoryAdjustView.as_view(), name="inventory-adjust"),
    path("transfer/", StockTransferViewSet.as_view({"post": "create"}), name="inventory-transfer-create"),
    path("", include(router.urls)),
]
