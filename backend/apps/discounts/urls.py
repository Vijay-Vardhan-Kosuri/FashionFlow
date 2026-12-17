from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import CouponUsageViewSet, CouponViewSet, PromotionalBannerViewSet, PromotionViewSet

router = DefaultRouter()
router.register("coupons", CouponViewSet, basename="coupon")
router.register("promotions", PromotionViewSet, basename="promotion")
router.register("usages", CouponUsageViewSet, basename="coupon-usage")
router.register("banners", PromotionalBannerViewSet, basename="promotional-banner")

urlpatterns = [
    path("", include(router.urls)),
]
