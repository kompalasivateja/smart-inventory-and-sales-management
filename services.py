"""Business rules that change stock. Each one runs inside a database transaction."""
from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from .models import Product, PurchaseOrder, Sale, SaleItem

PAISA = Decimal("0.01")


@transaction.atomic
def create_sale(*, user, customer_name, items):
    # Merge repeated rows of the same product so stock is checked against the sum
    wanted = defaultdict(int)
    for row in items:
        wanted[row["product"]] += row["quantity"]

    # Lock in primary-key order to avoid deadlocks between concurrent checkouts
    products = {
        p.pk: p
        for p in Product.objects.select_for_update().filter(pk__in=wanted).order_by("pk")
    }

    for pk, qty in wanted.items():
        if pk not in products:
            raise ValidationError({"error": f"Product {pk} does not exist."})
        if products[pk].quantity < qty:
            p = products[pk]
            raise ValidationError({"error": f"Insufficient stock for {p.name}: {p.quantity} left."})

    sale = Sale.objects.create(customer_name=customer_name, created_by=user)
    subtotal = tax_total = cost_total = Decimal("0.00")

    for pk, qty in wanted.items():
        product = products[pk]
        line = product.selling_price * qty
        SaleItem.objects.create(
            sale=sale, product=product, quantity=qty, unit_price=product.selling_price,
            unit_cost=product.cost_price, tax_rate=product.tax_rate,
        )
        product.quantity -= qty
        product.save(update_fields=["quantity"])
        subtotal += line
        tax_total += (line * product.tax_rate / 100).quantize(PAISA, rounding=ROUND_HALF_UP)
        cost_total += product.cost_price * qty

    sale.subtotal = subtotal
    sale.tax_total = tax_total
    sale.total = subtotal + tax_total
    sale.cost_total = cost_total
    sale.save()
    return sale


def _lock_open_order(order_id):
    order = PurchaseOrder.objects.select_for_update().get(pk=order_id)
    if order.status != PurchaseOrder.Status.OPEN:
        raise ValidationError({"error": "Only open orders can be changed."})
    return order


@transaction.atomic
def receive_purchase(order_id):
    order = _lock_open_order(order_id)
    product = Product.objects.select_for_update().get(pk=order.product_id)
    product.quantity += order.quantity
    product.cost_price = order.unit_cost  # latest purchase cost
    product.save(update_fields=["quantity", "cost_price"])
    order.status = PurchaseOrder.Status.RECEIVED
    order.received_at = timezone.now()
    order.save(update_fields=["status", "received_at"])
    return order


@transaction.atomic
def cancel_purchase(order_id):
    order = _lock_open_order(order_id)
    order.status = PurchaseOrder.Status.CANCELLED
    order.save(update_fields=["status"])
    return order
