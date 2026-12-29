from datetime import timedelta

from django.db.models import DecimalField, F, ProtectedError, Sum
from django.db.models.functions import TruncDate
from django.http import FileResponse
from django.utils import timezone
from rest_framework import filters, mixins, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from . import services
from .invoices import build_invoice_pdf
from .models import Product, PurchaseOrder, Sale, SaleItem, Supplier
from .permissions import IsManager, IsManagerOrReadOnly
from .serializers import (CheckoutSerializer, ProductSerializer, PurchaseOrderSerializer,
                          SaleSerializer, SupplierSerializer)

MONEY = DecimalField(max_digits=14, decimal_places=2)


class ProtectedDeleteMixin:
    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            raise ValidationError({"error": "Cannot delete: it is used in sales or purchase orders."})


class SupplierViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    queryset = Supplier.objects.all().order_by("name")
    serializer_class = SupplierSerializer
    permission_classes = [IsManager]


class ProductViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    queryset = Product.objects.select_related("supplier").order_by("name")
    serializer_class = ProductSerializer
    permission_classes = [IsManagerOrReadOnly]
    filter_backends = [filters.SearchFilter]
    search_fields = ["sku", "name", "category"]


class PurchaseOrderViewSet(mixins.CreateModelMixin, mixins.ListModelMixin,
                           mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    """Orders cannot be edited or deleted; they are received or cancelled."""
    queryset = PurchaseOrder.objects.select_related("supplier", "product").order_by("-created_at")
    serializer_class = PurchaseOrderSerializer
    permission_classes = [IsManager]

    @action(detail=True, methods=["post"])
    def receive(self, request, pk=None):
        order = services.receive_purchase(self.get_object().pk)
        return Response(self.get_serializer(order).data)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        order = services.cancel_purchase(self.get_object().pk)
        return Response(self.get_serializer(order).data)


class SaleViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = SaleSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        sales = Sale.objects.prefetch_related("items__product").order_by("-created_at")
        # Cashiers only see their own bills
        return sales if self.request.user.is_staff else sales.filter(created_by=self.request.user)

    @action(detail=False, methods=["post"])
    def checkout(self, request):
        form = CheckoutSerializer(data=request.data)
        form.is_valid(raise_exception=True)
        sale = services.create_sale(user=request.user, **form.validated_data)
        return Response(self.get_serializer(sale).data, status=201)

    @action(detail=True, methods=["get"])
    def invoice(self, request, pk=None):
        sale = self.get_object()
        return FileResponse(build_invoice_pdf(sale), as_attachment=True,
                            filename=f"{sale.invoice_number}.pdf", content_type="application/pdf")


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def me(request):
    return Response({"username": request.user.username, "is_manager": request.user.is_staff})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def low_stock(request):
    products = Product.objects.select_related("supplier").filter(
        quantity__lte=F("reorder_level")).order_by("quantity")
    return Response(ProductSerializer(products, many=True, context={"request": request}).data)


@api_view(["GET"])
@permission_classes([IsManager])
def dashboard(request):
    today = timezone.localdate()
    start = today - timedelta(days=29)
    totals = Sale.objects.aggregate(total=Sum("total"), subtotal=Sum("subtotal"), cost=Sum("cost_total"))
    revenue = totals["total"] or 0

    stock_value = Product.objects.aggregate(
        v=Sum(F("quantity") * F("cost_price"), output_field=MONEY))["v"] or 0
    top = (SaleItem.objects.values("product__name")
           .annotate(units=Sum("quantity"), revenue=Sum(F("quantity") * F("unit_price"), output_field=MONEY))
           .order_by("-units")[:5])

    by_day = {
        row["day"]: row["revenue"]
        for row in Sale.objects.annotate(day=TruncDate("created_at"))
        .filter(day__gte=start).values("day").annotate(revenue=Sum("total"))
    }
    daily = [
        {"date": d.isoformat(), "revenue": float(by_day.get(d, 0))}
        for d in (start + timedelta(days=i) for i in range(30))
    ]

    return Response({
        "today_sales": by_day.get(today, 0),
        "total_revenue": revenue,
        "gross_profit": (totals["subtotal"] or 0) - (totals["cost"] or 0),
        "stock_value": stock_value,
        "product_count": Product.objects.count(),
        "low_stock_count": Product.objects.filter(quantity__lte=F("reorder_level")).count(),
        "top_products": list(top),
        "daily_sales": daily,
    })
