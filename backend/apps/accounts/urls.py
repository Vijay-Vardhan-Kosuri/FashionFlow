from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import ApplicationSettingViewSet, EmployeeRecordViewSet, UserViewSet

router = DefaultRouter()
router.register("users", UserViewSet, basename="user")
router.register("employees", EmployeeRecordViewSet, basename="employee")
router.register("settings", ApplicationSettingViewSet, basename="setting")

urlpatterns = [
    path("", include(router.urls)),
]
