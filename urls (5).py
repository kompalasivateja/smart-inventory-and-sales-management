from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("products", views.ProductViewSet)
router.register("suppliers", views.SupplierViewSet)
router.register("purchases", views.PurchaseOrderViewSet)
router.register("sales", views.SaleViewSet, basename="sale")

urlpatterns = [
    path("", include(router.urls)),
    path("me/", views.me),
    path("low-stock/", views.low_stock),
    path("dashboard/", views.dashboard),
]
