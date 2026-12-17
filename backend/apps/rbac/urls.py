from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import PermissionViewSet, RoleViewSet, StoreViewSet, UserRoleViewSet

router = DefaultRouter()
router.register("stores", StoreViewSet, basename="store")
router.register("permissions", PermissionViewSet, basename="permission")
router.register("roles", RoleViewSet, basename="role")
router.register("user-roles", UserRoleViewSet, basename="user-role")

urlpatterns = [
    path("", include(router.urls)),
]
