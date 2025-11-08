# Generated manually to recreate product table with new schema

from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("api", "0003_employee"),
    ]

    operations = [
        # Delete the old product table
        migrations.DeleteModel(
            name="Product",
        ),
        # Recreate with new schema
        migrations.CreateModel(
            name="Product",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "product_id",
                    models.CharField(
                        db_index=True,
                        help_text="Unique product identifier (e.g., FUR-BO-10000330)",
                        max_length=50,
                        unique=True,
                    ),
                ),
                (
                    "category",
                    models.CharField(
                        choices=[
                            ("Furniture", "Furniture"),
                            ("Office Supplies", "Office Supplies"),
                            ("Technology", "Technology"),
                        ],
                        db_index=True,
                        help_text="Main product category",
                        max_length=50,
                    ),
                ),
                (
                    "sub_category",
                    models.CharField(
                        choices=[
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
                        ],
                        db_index=True,
                        help_text="Product sub-category",
                        max_length=50,
                    ),
                ),
                (
                    "product_name",
                    models.CharField(
                        help_text="Full product name/description", max_length=500
                    ),
                ),
                (
                    "price",
                    models.DecimalField(
                        decimal_places=2,
                        help_text="Product price in USD",
                        max_digits=10,
                    ),
                ),
            ],
            options={
                "verbose_name": "Product",
                "verbose_name_plural": "Products",
                "db_table": "product",
                "ordering": ["product_id"],
            },
        ),
    ]
