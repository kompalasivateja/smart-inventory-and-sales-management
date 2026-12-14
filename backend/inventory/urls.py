from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SupplierViewSet, ProductViewSet, PurchaseOrderViewSet, SaleViewSet, low_stock, dashboard
router = DefaultRouter()
router.register("products", ProductViewSet)
router.register("suppliers", SupplierViewSet)
router.register("purchases", PurchaseOrderViewSet)
router.register("sales", SaleViewSet)
urlpatterns = [path("",include(router.urls)),path("low-stock/",low_stock),path("dashboard/",dashboard)]
