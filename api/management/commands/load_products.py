from django.core.management.base import BaseCommand
from django.db import transaction
from decimal import Decimal
import pandas as pd
from api.models import Product


class Command(BaseCommand):
    help = "Load product data from Products_list.xlsx into the database"

    def add_arguments(self, parser):
        parser.add_argument(
            "--file",
            type=str,
            default="data/Products_list.xlsx",
            help="Path to the Excel file (default: data/Products_list.xlsx)",
        )
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Clear existing product data before loading",
        )

    def handle(self, *args, **options):
        file_path = options["file"]
        clear_existing = options["clear"]

        self.stdout.write(f"Reading data from {file_path}...")

        try:
            # Read Excel file
            df = pd.read_excel(file_path)

            self.stdout.write(
                self.style.SUCCESS(f"Found {len(df)} rows in the Excel file")
            )

            # Clear existing data if requested
            if clear_existing:
                deleted_count = Product.objects.all().delete()[0]
                self.stdout.write(
                    self.style.WARNING(f"Deleted {deleted_count} existing products")
                )

            # Load data into database
            products_to_create = []
            skipped = 0

            for _, row in df.iterrows():
                # Check if product already exists
                if Product.objects.filter(product_id=row["Product ID"]).exists():
                    skipped += 1
                    continue

                product = Product(
                    product_id=row["Product ID"],
                    category=row["Category"],
                    sub_category=row["Sub-Category"],
                    product_name=row["Product Name"],
                    price=Decimal(str(row["Price"])),
                )
                products_to_create.append(product)

            # Bulk create for better performance
            if products_to_create:
                with transaction.atomic():
                    Product.objects.bulk_create(products_to_create, batch_size=500)
                    self.stdout.write(
                        self.style.SUCCESS(
                            f"Successfully created {len(products_to_create)} products"
                        )
                    )

            if skipped > 0:
                self.stdout.write(
                    self.style.WARNING(
                        f"Skipped {skipped} products (already exist in database)"
                    )
                )

            # Display summary
            total_products = Product.objects.count()
            self.stdout.write(
                self.style.SUCCESS(f"\nTotal products in database: {total_products}")
            )

            # Show breakdown by category
            self.stdout.write("\nProducts by category:")
            for category in ["Furniture", "Office Supplies", "Technology"]:
                count = Product.objects.filter(category=category).count()
                self.stdout.write(f"  {category}: {count} products")

            # Show breakdown by sub-category
            self.stdout.write("\nProducts by sub-category:")
            from django.db.models import Count

            for sub_cat in (
                Product.objects.values("sub_category")
                .annotate(count=Count("id"))
                .order_by("sub_category")
            ):
                self.stdout.write(
                    f"  {sub_cat['sub_category']}: {sub_cat['count']} products"
                )

        except FileNotFoundError:
            self.stdout.write(self.style.ERROR(f"File not found: {file_path}"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error loading data: {str(e)}"))
