from django.db import models


class Customer(models.Model):
    class Meta:
        db_table = "customer"
        verbose_name = "Customer"
        verbose_name_plural = "Customers"
        ordering = ["customer_id"]

    customer_id = models.IntegerField(
        unique=True,
        db_index=True,
        help_text="Unique customer identifier",
    )
    customer_name = models.CharField(
        max_length=255,
        help_text="Full name of the customer",
    )
    country = models.CharField(
        max_length=100,
        db_index=True,
        help_text="Country where customer is located",
    )
    city = models.CharField(
        max_length=100,
        db_index=True,
        help_text="City where customer is located",
    )
    state = models.CharField(
        max_length=100,
        db_index=True,
        help_text="State/Province where customer is located",
    )
    postal_code = models.IntegerField(
        help_text="Postal/ZIP code",
    )
    region = models.CharField(
        max_length=50,
        db_index=True,
        help_text="Geographic region (e.g., East, West, South, Central)",
    )

    def __str__(self):
        return f"{self.customer_name} ({self.customer_id})"

    def __repr__(self):
        return f"<Customer: {self.customer_id} - {self.customer_name}>"
