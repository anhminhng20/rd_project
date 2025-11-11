from typing import TYPE_CHECKING, Any
from django.db import models
from api.models.customer import Customer
from api.models.employee import Employee

if TYPE_CHECKING:
    pass


class Order(models.Model):
    """
    Order table - represents a single customer order
    One order can contain multiple products (OrderItems)
    """

    if TYPE_CHECKING:
        items: Any  # Related manager for OrderItem

    class Meta:
        db_table = "order"
        verbose_name = "Order"
        verbose_name_plural = "Orders"
        ordering = ["-order_date", "order_id"]
        indexes = [
            models.Index(fields=["order_id"]),
            models.Index(fields=["order_date"]),
            models.Index(fields=["-order_date"]),
        ]

    order_id = models.CharField(
        max_length=50,
        unique=True,
        db_index=True,
        help_text="Unique order identifier (e.g., CA-2024-152156)",
    )

    order_date = models.DateField(
        db_index=True, help_text="Date when the order was placed"
    )

    # Foreign Keys
    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        to_field="customer_id",
        db_column="customer_id",
        related_name="orders",
        help_text="Customer who placed the order",
    )

    employee = models.ForeignKey(
        Employee,
        on_delete=models.PROTECT,
        to_field="employee_id",
        db_column="employee_id",
        related_name="orders",
        help_text="Employee/Sales person who handled the order",
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Order {self.order_id} - {self.order_date}"

    def __repr__(self):
        return f"<Order: {self.order_id} - {self.customer.customer_name}>"  # type: ignore

    @property
    def month(self) -> int:
        """Get month from order_date"""
        return self.order_date.month  # type: ignore

    @property
    def year(self) -> int:
        """Get year from order_date"""
        return self.order_date.year  # type: ignore

    @property
    def month_year(self) -> str:
        """Get month-year string in format M-YYYY"""
        return f"{self.order_date.month}-{self.order_date.year}"  # type: ignore

    @property
    def total_items(self):
        """Get total number of different items in this order"""
        return self.items.count()

    @property
    def total_quantity(self):
        """Get total quantity of all items in this order"""
        return sum(item.quantity for item in self.items.all())

    @property
    def total_sales(self):
        """Get total sales amount for this order"""
        return sum(item.sales for item in self.items.all())

    @property
    def total_profit(self):
        """Get total profit for this order"""
        return sum(item.profit for item in self.items.all())
