from django.test import TestCase
from .models import Supplier, Product
class ProductTests(TestCase):
    def test_low_stock_flag(self):
        p=Product.objects.create(sku="T-1",name="Test",cost_price=10,selling_price=15,quantity=2,reorder_level=5)
        self.assertTrue(p.is_low_stock)
