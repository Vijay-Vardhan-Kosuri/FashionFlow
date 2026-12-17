from django.urls import path
from .views import CartAddItemView, CartApplyCouponView, CartClearView, CartUpdateItemView, CartView

urlpatterns = [
    path("", CartView.as_view(), name="cart-detail"),
    path("items/", CartAddItemView.as_view(), name="cart-add-item"),
    path("items/<int:item_id>/", CartUpdateItemView.as_view(), name="cart-update-item"),
    path("apply-coupon/", CartApplyCouponView.as_view(), name="cart-apply-coupon"),
    path("clear/", CartClearView.as_view(), name="cart-clear"),
]
