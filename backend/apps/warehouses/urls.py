from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import WarehouseUserViewSet, WarehouseViewSet

router = DefaultRouter()
router.register("users", WarehouseUserViewSet, basename="warehouse-user")
router.register("", WarehouseViewSet, basename="warehouse")

urlpatterns = [
    path("", include(router.urls)),
]
