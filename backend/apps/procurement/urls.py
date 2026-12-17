from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import PurchaseOrderViewSet

router = DefaultRouter()
router.register("purchase-orders", PurchaseOrderViewSet, basename="purchase-order")
router.register("", PurchaseOrderViewSet, basename="po")

urlpatterns = [
    path("", include(router.urls)),
]
