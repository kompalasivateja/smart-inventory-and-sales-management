from django.contrib import admin
from .models import Supplier, Product, PurchaseOrder, Sale, SaleItem
admin.site.register(Supplier)
admin.site.register(Product)
admin.site.register(PurchaseOrder)
admin.site.register(Sale)
admin.site.register(SaleItem)
