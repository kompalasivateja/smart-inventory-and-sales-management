from datetime import timedelta
from decimal import Decimal
from random import Random

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from inventory import services
from inventory.models import Product, PurchaseOrder, Sale, Supplier

PRODUCTS = [
    # sku, name, category, cost, price, gst, qty, reorder
    ("GRO-001", "Basmati Rice 5kg", "Grocery", 380, 460, 5, 60, 10),
    ("GRO-002", "Sunflower Oil 1L", "Grocery", 118, 140, 5, 80, 15),
    ("GRO-003", "Toor Dal 1kg", "Grocery", 130, 158, 5, 45, 10),
    ("SNK-001", "Butter Biscuits", "Snacks", 22, 30, 18, 120, 25),
    ("SNK-002", "Masala Noodles 4-pack", "Snacks", 42, 55, 12, 90, 20),
    ("PER-001", "Bathing Soap", "Personal Care", 28, 38, 18, 70, 15),
    ("PER-002", "Toothpaste 150g", "Personal Care", 72, 95, 18, 40, 10),
    ("STA-001", "Notebook A4", "Stationery", 35, 50, 12, 55, 10),
]


class Command(BaseCommand):
    help = "Load sample suppliers, products, purchase orders and 30 days of sales."

    @transaction.atomic
    def handle(self, *args, **options):
        if Product.objects.exists():
            self.stdout.write("Products already exist; nothing was changed.")
            return

        rng = Random(7)
        supplier = Supplier.objects.create(
            name="Demo Wholesale Traders", contact_person="Demo Contact",
            email="orders@example.com", phone="00000 00000",
        )
        products = [
            Product.objects.create(
                sku=sku, name=name, category=cat, supplier=supplier, cost_price=cost,
                selling_price=price, tax_rate=gst, quantity=qty + 100, reorder_level=reorder,
            )
            for sku, name, cat, cost, price, gst, qty, reorder in PRODUCTS
        ]

        user = get_user_model().objects.filter(is_staff=True).first()
        for days_ago in range(29, -1, -1):
            for _ in range(rng.randint(1, 4)):
                items = [{"product": p.pk, "quantity": rng.randint(1, 3)}
                         for p in rng.sample(products, rng.randint(1, 3))]
                sale = services.create_sale(user=user, customer_name="", items=items)
                Sale.objects.filter(pk=sale.pk).update(
                    created_at=timezone.now() - timedelta(days=days_ago))

        # Leave two products low on stock so the alerts have something to show
        Product.objects.filter(sku="STA-001").update(quantity=4)
        Product.objects.filter(sku="PER-002").update(quantity=7)
        PurchaseOrder.objects.create(
            supplier=supplier, product=Product.objects.get(sku="STA-001"),
            quantity=50, unit_cost=Decimal("35.00"),
        )
        self.stdout.write(self.style.SUCCESS("Demo data loaded."))
