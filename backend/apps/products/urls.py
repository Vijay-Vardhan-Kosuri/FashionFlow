from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import (
    BrandViewSet,
    CollectionViewSet,
    PriceHistoryViewSet,
    ProductAttributeViewSet,
    ProductCategoryViewSet,
    ProductColorViewSet,
    ProductImageViewSet,
    ProductSizeViewSet,
    ProductSubcategoryViewSet,
    ProductVariantViewSet,
    ProductViewSet,
    SizeChartViewSet,
)

router = DefaultRouter()
router.register("categories", ProductCategoryViewSet, basename="product-category")
router.register("subcategories", ProductSubcategoryViewSet, basename="product-subcategory")
router.register("brands", BrandViewSet, basename="brand")
router.register("collections", CollectionViewSet, basename="collection")
router.register("sizes", ProductSizeViewSet, basename="product-size")
router.register("colors", ProductColorViewSet, basename="product-color")
router.register("size-charts", SizeChartViewSet, basename="size-chart")
router.register("images", ProductImageViewSet, basename="product-image")
router.register("attributes", ProductAttributeViewSet, basename="product-attribute")
router.register("price-history", PriceHistoryViewSet, basename="price-history")
router.register("variants", ProductVariantViewSet, basename="product-variant")
router.register("", ProductViewSet, basename="product")

urlpatterns = [
    path("", include(router.urls)),
]
