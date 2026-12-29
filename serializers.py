from rest_framework import serializers

from .models import Product, PurchaseOrder, Sale, SaleItem, Supplier


class HideFromCashiersMixin:
    """Remove cost and profit figures for users who are not managers."""

    manager_only_fields = ()

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get("request")
        if not (request and request.user.is_staff):
            for field in self.manager_only_fields:
                data.pop(field, None)
        return data


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = "__all__"


class ProductSerializer(HideFromCashiersMixin, serializers.ModelSerializer):
    manager_only_fields = ("cost_price",)
    is_low_stock = serializers.ReadOnlyField()
    supplier_name = serializers.CharField(source="supplier.name", read_only=True, default="")

    class Meta:
        model = Product
        fields = "__all__"


class PurchaseOrderSerializer(serializers.ModelSerializer):
    total = serializers.ReadOnlyField()
    product_name = serializers.CharField(source="product.name", read_only=True)
    supplier_name = serializers.CharField(source="supplier.name", read_only=True)

    class Meta:
        model = PurchaseOrder
        fields = "__all__"
        read_only_fields = ("status", "created_at", "received_at")


class SaleItemSerializer(HideFromCashiersMixin, serializers.ModelSerializer):
    manager_only_fields = ("unit_cost",)
    line_total = serializers.ReadOnlyField()
    product_name = serializers.CharField(source="product.name", read_only=True)

    class Meta:
        model = SaleItem
        fields = ("id", "product", "product_name", "quantity", "unit_price",
                  "unit_cost", "tax_rate", "line_total")


class SaleSerializer(HideFromCashiersMixin, serializers.ModelSerializer):
    manager_only_fields = ("cost_total", "profit")
    items = SaleItemSerializer(many=True, read_only=True)
    invoice_number = serializers.ReadOnlyField()
    profit = serializers.ReadOnlyField()

    class Meta:
        model = Sale
        fields = ("id", "invoice_number", "customer_name", "created_at", "subtotal",
                  "tax_total", "total", "cost_total", "profit", "items")


class CheckoutItemSerializer(serializers.Serializer):
    product = serializers.IntegerField(min_value=1)
    quantity = serializers.IntegerField(min_value=1, max_value=100000)


class CheckoutSerializer(serializers.Serializer):
    customer_name = serializers.CharField(max_length=150, required=False, allow_blank=True, default="")
    items = CheckoutItemSerializer(many=True, allow_empty=False)
