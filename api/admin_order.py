from django.contrib import admin
from api.models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    """Inline display of order items within the Order admin"""

    model = OrderItem
    extra = 0
    fields = ["row_id", "product", "quantity", "price", "discount", "sales", "profit"]
    readonly_fields = ["row_id"]
    can_delete = False


@admin.register(Order)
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


@admin.register(OrderItem)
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
