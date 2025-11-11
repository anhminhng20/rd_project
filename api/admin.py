from django.contrib import admin
from django.urls import path
from api.models import Product, Customer, Employee, Order, OrderItem


class CustomAdminSite(admin.AdminSite):
    site_header = "RD Project Administration"
    site_title = "RD Project Admin"
    index_title = "Welcome to RD Project Admin Portal"

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                "import-csv/", self.admin_view(self.import_csv_view), name="import_csv"
            ),
        ]
        return custom_urls + urls

    def import_csv_view(self, request):
        from api.views import import_csv_view

        return import_csv_view(request)


admin_site = CustomAdminSite(name="custom_admin")


@admin.register(Product, site=admin_site)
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


@admin.register(Customer, site=admin_site)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ["id", "customer_id", "customer_name", "city", "state", "region"]
    search_fields = ["customer_id", "customer_name", "city", "state"]
    list_filter = ["region", "state", "country"]
    ordering = ["customer_id"]


@admin.register(Employee, site=admin_site)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ["id", "employee_id", "sales_person", "segment_group"]
    search_fields = ["employee_id", "sales_person"]
    list_filter = ["segment_group"]
    ordering = ["employee_id"]


# Order and OrderItem Admin Classes
class OrderItemInline(admin.TabularInline):
    """Inline display of order items within the Order admin"""

    model = OrderItem
    extra = 0
    fields = ["row_id", "product", "quantity", "price", "discount", "sales", "profit"]
    readonly_fields = ["row_id"]
    can_delete = False


@admin.register(Order, site=admin_site)
class OrderAdmin(admin.ModelAdmin):
    list_display = [
        "order_id",
        "order_date",
        "customer",
        "employee",
        "total_items",
        "total_sales",
        "total_profit",
        "year",
        "month",
    ]
    list_filter = ["order_date", "employee", "customer"]
    search_fields = ["order_id", "customer__customer_name", "employee__sales_person"]
    date_hierarchy = "order_date"
    readonly_fields = [
        "created_at",
        "updated_at",
        "month",
        "year",
        "month_year",
        "total_items",
        "total_sales",
        "total_profit",
        "total_quantity",
    ]
    ordering = ["-order_date", "order_id"]

    fieldsets = (
        ("Order Information", {"fields": ("order_id", "order_date")}),
        ("Related Entities", {"fields": ("customer", "employee")}),
        (
            "Date Dimensions (Auto-calculated)",
            {"fields": ("month", "year", "month_year"), "classes": ("collapse",)},
        ),
        (
            "Order Summary",
            {
                "fields": (
                    "total_items",
                    "total_quantity",
                    "total_sales",
                    "total_profit",
                ),
                "classes": ("collapse",),
            },
        ),
        (
            "Timestamps",
            {"fields": ("created_at", "updated_at"), "classes": ("collapse",)},
        ),
    )

    inlines = [OrderItemInline]

    def get_queryset(self, request):
        """Optimize queries by selecting related objects"""
        queryset = super().get_queryset(request)
        return queryset.select_related("customer", "employee").prefetch_related("items")


@admin.register(OrderItem, site=admin_site)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = [
        "row_id",
        "order",
        "product",
        "quantity",
        "price",
        "discount",
        "sales",
        "profit",
        "profit_margin",
    ]
    list_filter = ["order__order_date", "product__category", "product__sub_category"]
    search_fields = [
        "row_id",
        "order__order_id",
        "product__product_name",
        "product__product_id",
    ]
    readonly_fields = ["profit_margin", "discounted_amount", "net_sales"]
    ordering = ["-order__order_date", "row_id"]

    fieldsets = (
        ("Item Information", {"fields": ("row_id", "order", "product")}),
        (
            "Transaction Details",
            {"fields": ("quantity", "price", "discount", "sales", "profit")},
        ),
        (
            "Calculated Fields",
            {
                "fields": ("profit_margin", "discounted_amount", "net_sales"),
                "classes": ("collapse",),
            },
        ),
    )

    def get_queryset(self, request):
        """Optimize queries by selecting related objects"""
        queryset = super().get_queryset(request)
        return queryset.select_related(
            "order", "product", "order__customer", "order__employee"
        )

    def profit_margin(self, obj):
        """Display profit margin as percentage"""
        return f"{obj.profit_margin:.2f}%"

    profit_margin.short_description = "Profit Margin"  # type: ignore


# Register models with default admin site as well
admin.site.register(Product, ProductAdmin)
admin.site.register(Customer, CustomerAdmin)
admin.site.register(Employee, EmployeeAdmin)
admin.site.register(Order, OrderAdmin)
admin.site.register(OrderItem, OrderItemAdmin)
