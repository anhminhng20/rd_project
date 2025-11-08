from django.contrib import admin
from api.models import Product, Customer, Employee


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "product_id",
        "product_name",
        "category",
        "sub_category",
        "price",
    ]
    search_fields = ["product_id", "product_name"]
    list_filter = ["category", "sub_category"]
    ordering = ["product_id"]


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ["id", "customer_id", "customer_name", "city", "state", "region"]
    search_fields = ["customer_id", "customer_name", "city", "state"]
    list_filter = ["region", "state", "country"]
    ordering = ["customer_id"]


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ["id", "employee_id", "sales_person", "segment_group"]
    search_fields = ["employee_id", "sales_person"]
    list_filter = ["segment_group"]
    ordering = ["employee_id"]
