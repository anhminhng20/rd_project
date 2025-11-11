from typing import TYPE_CHECKING
from decimal import Decimal
from django.db import models
from api.models.order import Order
from api.models.product import Product

if TYPE_CHECKING:
    pass


class OrderItem(models.Model):
    """
    OrderItem table - represents individual products within an order
    This is the line-item/detail table
    """

    class Meta:
        db_table = "order_item"
        verbose_name = "Order Item"
        verbose_name_plural = "Order Items"
        ordering = ["order", "row_id"]
        indexes = [
            models.Index(fields=["order", "row_id"]),
            models.Index(fields=["product"]),
        ]

    row_id = models.IntegerField(
        unique=True,
        db_index=True,
        help_text="Unique row identifier from source data",
    )

    # Foreign Keys
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
        help_text="Order this item belongs to",
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        to_field="product_id",
        db_column="product_id",
        related_name="order_items",
        help_text="Product that was sold",
    )

    # Transaction details
    sales = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        help_text="Total sales amount for this line item in USD",
    )

    quantity = models.IntegerField(help_text="Quantity of products sold")

    price = models.DecimalField(
        max_digits=10, decimal_places=2, help_text="Unit price of the product"
    )

    discount = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        default=Decimal("0.0000"),
        help_text="Discount rate applied (0.0 to 1.0)",
    )

    profit = models.DecimalField(
        max_digits=12, decimal_places=2, help_text="Profit from this line item"
    )

    def __str__(self):
        return f"{self.order.order_id} - {self.product.product_name} x{self.quantity}"  # type: ignore

    def __repr__(self):
        return f"<OrderItem: {self.row_id} - {self.order.order_id}>"  # type: ignore

    @property
    def profit_margin(self) -> Decimal:
        """Calculate profit margin percentage"""
        if self.sales > 0:
            return (self.profit / self.sales) * 100  # type: ignore
        return Decimal(0)

    @property
    def discounted_amount(self) -> Decimal:
        """Calculate the discount amount"""
        return self.price * self.quantity * self.discount  # type: ignore

    @property
    def net_sales(self) -> Decimal:
        """Calculate net sales after discount"""
        return self.sales - self.discounted_amount  # type: ignore
