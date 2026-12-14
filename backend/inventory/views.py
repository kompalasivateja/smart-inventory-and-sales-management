from decimal import Decimal
from io import BytesIO
from django.db import transaction
from django.db.models import Sum, F
from django.db.models.functions import TruncDate
from django.http import FileResponse
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from reportlab.pdfgen import canvas
from .models import Supplier, Product, PurchaseOrder, Sale, SaleItem
from .serializers import SupplierSerializer, ProductSerializer, PurchaseOrderSerializer, SaleSerializer

class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.all().order_by("name")
    serializer_class = SupplierSerializer

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related("supplier").all().order_by("name")
    serializer_class = ProductSerializer

class PurchaseOrderViewSet(viewsets.ModelViewSet):
    queryset = PurchaseOrder.objects.select_related("supplier","product").all().order_by("-created_at")
    serializer_class = PurchaseOrderSerializer
    @action(detail=True, methods=["post"])
    @transaction.atomic
    def receive(self, request, pk=None):
        order = self.get_object()
        if order.status != "OPEN": return Response({"error":"Only open orders can be received."}, status=400)
        product = Product.objects.select_for_update().get(pk=order.product_id)
        product.quantity += order.quantity
        product.cost_price = order.unit_cost
        product.save(update_fields=["quantity","cost_price"])
        order.status = "RECEIVED"; order.received_at = timezone.now(); order.save()
        return Response(PurchaseOrderSerializer(order).data)

class SaleViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Sale.objects.prefetch_related("items").all().order_by("-created_at")
    serializer_class = SaleSerializer
    @action(detail=False, methods=["post"])
    @transaction.atomic
    def checkout(self, request):
        customer = request.data.get("customer_name", "")
        items = request.data.get("items", [])
        if not items: return Response({"error":"Add at least one item."}, status=400)
        sale = Sale.objects.create(customer_name=customer, created_by=request.user)
        total = Decimal("0.00"); cost_total = Decimal("0.00")
        try:
            for row in items:
                product = Product.objects.select_for_update().get(pk=row["product"])
                qty = int(row["quantity"])
                if qty <= 0: raise ValueError("Quantity must be greater than zero.")
                if product.quantity < qty: raise ValueError(f"Insufficient stock for {product.name}.")
                SaleItem.objects.create(sale=sale, product=product, quantity=qty,
                    unit_price=product.selling_price, unit_cost=product.cost_price)
                product.quantity -= qty; product.save(update_fields=["quantity"])
                total += product.selling_price * qty; cost_total += product.cost_price * qty
            sale.total = total; sale.cost_total = cost_total; sale.save()
        except (Product.DoesNotExist, KeyError, ValueError, TypeError) as exc:
            transaction.set_rollback(True)
            return Response({"error":str(exc)}, status=400)
        return Response(SaleSerializer(sale).data, status=201)
    @action(detail=True, methods=["get"])
    def invoice(self, request, pk=None):
        sale = self.get_object()
        buffer = BytesIO(); pdf = canvas.Canvas(buffer)
        pdf.setTitle(f"Invoice {sale.id}")
        pdf.drawString(50, 800, "SMART INVENTORY - SALES INVOICE")
        pdf.drawString(50, 775, f"Invoice #: {sale.id}")
        pdf.drawString(50, 755, f"Date: {sale.created_at:%d-%m-%Y %H:%M}")
        pdf.drawString(50, 735, f"Customer: {sale.customer_name or 'Walk-in customer'}")
        y = 700
        pdf.drawString(50,y,"Product"); pdf.drawString(300,y,"Qty"); pdf.drawString(370,y,"Price"); pdf.drawString(470,y,"Total")
        for item in sale.items.select_related("product"):
            y -= 22
            pdf.drawString(50,y,item.product.name[:35]); pdf.drawString(300,y,str(item.quantity))
            pdf.drawString(370,y,f"Rs. {item.unit_price:.2f}"); pdf.drawString(470,y,f"Rs. {item.line_total:.2f}")
        y -= 35; pdf.drawString(370,y,f"Grand Total: Rs. {sale.total:.2f}")
        pdf.save(); buffer.seek(0)
        return FileResponse(buffer, as_attachment=True, filename=f"invoice_{sale.id}.pdf")

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def low_stock(request):
    products = Product.objects.filter(quantity__lte=F("reorder_level"))
    return Response(ProductSerializer(products, many=True).data)

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dashboard(request):
    sales = Sale.objects.all()
    today = timezone.localdate()
    today_sales = sales.filter(created_at__date=today).aggregate(total=Sum("total"))["total"] or 0
    all_sales = sales.aggregate(total=Sum("total"), cost=Sum("cost_total"))
    stock_value = Product.objects.aggregate(total=Sum(F("quantity")*F("cost_price")))["total"] or 0
    top = SaleItem.objects.values("product__name").annotate(units=Sum("quantity"), revenue=Sum(F("quantity")*F("unit_price"))).order_by("-units")[:5]
    daily = sales.annotate(day=TruncDate("created_at")).values("day").annotate(revenue=Sum("total")).order_by("day")[:30]
    return Response({
      "today_sales":today_sales, "total_revenue":all_sales["total"] or 0,
      "gross_profit":(all_sales["total"] or 0)-(all_sales["cost"] or 0),
      "stock_value":stock_value, "product_count":Product.objects.count(),
      "low_stock_count":Product.objects.filter(quantity__lte=F("reorder_level")).count(),
      "top_products":list(top), "daily_sales":[{"date":str(x["day"]),"revenue":x["revenue"]} for x in daily]
    })
