from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import ShipmentViewSet, ShippingMethodViewSet

router = DefaultRouter()
router.register("methods", ShippingMethodViewSet, basename="shipping-method")
router.register("shipments", ShipmentViewSet, basename="shipment")
router.register("", ShipmentViewSet, basename="shipment-root")

urlpatterns = [
    path("", include(router.urls)),
]
