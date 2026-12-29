from decimal import Decimal

from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .models import Product, PurchaseOrder, Sale, Supplier


class InventoryApiTests(APITestCase):
    def setUp(self):
        User = get_user_model()
        self.manager = User.objects.create_user("manager", password="test-pass-123", is_staff=True)
        self.cashier = User.objects.create_user("cashier", password="test-pass-123")
        self.supplier = Supplier.objects.create(name="Acme")
        self.product = Product.objects.create(
            sku="T-1", name="Widget", cost_price=10, selling_price=20,
            tax_rate=18, quantity=10, reorder_level=3,
        )
        self.client.force_authenticate(self.manager)

    def sell(self, *quantities):
        items = [{"product": self.product.pk, "quantity": q} for q in quantities]
        return self.client.post("/api/sales/checkout/", {"items": items}, format="json")

    def stock(self):
        self.product.refresh_from_db()
        return self.product.quantity

    def test_checkout_calculates_tax_and_reduces_stock(self):
        response = self.sell(2)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Decimal(response.data["total"]), Decimal("47.20"))
        self.assertEqual(response.data["profit"], Decimal("20.00"))
        self.assertEqual(self.stock(), 8)

    def test_checkout_rejects_overselling_across_repeated_rows(self):
        self.assertEqual(self.sell(6, 6).status_code, 400)
        self.assertEqual(self.stock(), 10)
        self.assertEqual(Sale.objects.count(), 0)

    def test_checkout_rejects_bad_quantity(self):
        self.assertEqual(self.sell(0).status_code, 400)
        self.assertEqual(self.sell(-5).status_code, 400)

    def test_purchase_can_be_received_only_once(self):
        order = PurchaseOrder.objects.create(
            supplier=self.supplier, product=self.product, quantity=5, unit_cost=12)
        url = f"/api/purchases/{order.pk}/receive/"
        self.assertEqual(self.client.post(url).status_code, 200)
        self.assertEqual(self.client.post(url).status_code, 400)
        self.assertEqual(self.stock(), 15)

    def test_sold_product_cannot_be_deleted(self):
        self.sell(1)
        response = self.client.delete(f"/api/products/{self.product.pk}/")
        self.assertEqual(response.status_code, 400)

    def test_cashier_permissions(self):
        self.client.force_authenticate(self.cashier)
        self.assertEqual(self.client.get("/api/dashboard/").status_code, 403)
        self.assertEqual(self.client.get("/api/suppliers/").status_code, 403)
        self.assertNotIn("cost_price", self.client.get("/api/products/").data[0])
        response = self.sell(1)
        self.assertEqual(response.status_code, 201)
        self.assertNotIn("profit", response.data)

    def test_invoice_needs_login_and_handles_markup_in_names(self):
        response = self.client.post("/api/sales/checkout/", {
            "customer_name": "<b>A & B", "items": [{"product": self.product.pk, "quantity": 1}],
        }, format="json")
        url = f"/api/sales/{response.data['id']}/invoice/"
        self.assertTrue(b"".join(self.client.get(url).streaming_content).startswith(b"%PDF"))
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(url).status_code, 401)

    def test_dashboard(self):
        self.sell(1)
        data = self.client.get("/api/dashboard/").data
        self.assertEqual(len(data["daily_sales"]), 30)
        self.assertEqual(data["daily_sales"][-1]["revenue"], 23.6)
