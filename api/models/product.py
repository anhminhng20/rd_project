from django.db import models


class Product(models.Model):
    class Meta:
        db_table = "product"
        verbose_name = "Product"
        verbose_name_plural = "Products"
        ordering = ["product_id"]

    CATEGORY_CHOICES = [
        ("Furniture", "Furniture"),
        ("Office Supplies", "Office Supplies"),
        ("Technology", "Technology"),
    ]

    SUB_CATEGORY_CHOICES = [
        ("Accessories", "Accessories"),
        ("Appliances", "Appliances"),
        ("Art", "Art"),
        ("Binders", "Binders"),
        ("Bookcases", "Bookcases"),
        ("Chairs", "Chairs"),
        ("Copiers", "Copiers"),
        ("Envelopes", "Envelopes"),
        ("Fasteners", "Fasteners"),
        ("Furnishings", "Furnishings"),
        ("Labels", "Labels"),
        ("Machines", "Machines"),
        ("Paper", "Paper"),
        ("Phones", "Phones"),
        ("Storage", "Storage"),
        ("Supplies", "Supplies"),
        ("Tables", "Tables"),
    ]

    product_id = models.CharField(
        max_length=50,
        unique=True,
        db_index=True,
        help_text="Unique product identifier (e.g., FUR-BO-10000330)",
    )
    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES,
        db_index=True,
        help_text="Main product category",
    )
    sub_category = models.CharField(
        max_length=50,
        choices=SUB_CATEGORY_CHOICES,
        db_index=True,
        help_text="Product sub-category",
    )
    product_name = models.CharField(
        max_length=500,
        help_text="Full product name/description",
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Product price in USD",
    )

    def __str__(self):
        return f"{self.product_name} (${self.price})"

    def __repr__(self):
        return f"<Product: {self.product_id} - {self.product_name}>"
