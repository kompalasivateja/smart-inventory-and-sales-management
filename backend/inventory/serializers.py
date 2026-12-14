from rest_framework import serializers
from .models import Supplier, Product, PurchaseOrder, Sale, SaleItem

class SupplierSerializer(serializers.ModelSerializer):
    class Meta: model = Supplier; fields = "__all__"

class ProductSerializer(serializers.ModelSerializer):
    is_low_stock = serializers.ReadOnlyField()
    supplier_name = serializers.CharField(source="supplier.name", read_only=True)
    class Meta: model = Product; fields = "__all__"

class PurchaseOrderSerializer(serializers.ModelSerializer):
    total = serializers.ReadOnlyField()
    product_name = serializers.CharField(source="product.name", read_only=True)
    supplier_name = serializers.CharField(source="supplier.name", read_only=True)
    class Meta: model = PurchaseOrder; fields = "__all__"; read_only_fields = ("status","created_at","received_at")

class SaleItemSerializer(serializers.ModelSerializer):
    line_total = serializers.ReadOnlyField()
    class Meta: model = SaleItem; fields = ("id","product","quantity","unit_price","unit_cost","line_total")

class SaleSerializer(serializers.ModelSerializer):
    items = SaleItemSerializer(many=True, read_only=True)
    profit = serializers.ReadOnlyField()
    class Meta: model = Sale; fields = ("id","customer_name","created_at","total","cost_total","profit","items")
