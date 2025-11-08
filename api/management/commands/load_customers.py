from django.core.management.base import BaseCommand
from django.db import transaction
import pandas as pd
from api.models import Customer


class Command(BaseCommand):
    help = "Load customer data from Customer_data.xlsx into the database"

    def add_arguments(self, parser):
        parser.add_argument(
            "--file",
            type=str,
            default="data/Customer_data.xlsx",
            help="Path to the Excel file (default: data/Customer_data.xlsx)",
        )
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Clear existing customer data before loading",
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
                deleted_count = Customer.objects.all().delete()[0]
                self.stdout.write(
                    self.style.WARNING(f"Deleted {deleted_count} existing customers")
                )

            # Load data into database
            customers_to_create = []
            skipped = 0

            for _, row in df.iterrows():
                # Check if customer already exists
                if Customer.objects.filter(customer_id=row["Customer ID"]).exists():
                    skipped += 1
                    continue

                customer = Customer(
                    customer_id=row["Customer ID"],
                    customer_name=row["Customer Name"],
                    country=row["Country"],
                    city=row["City"],
                    state=row["State"],
                    postal_code=row["Postal Code"],
                    region=row["Region"],
                )
                customers_to_create.append(customer)

            # Bulk create for better performance
            if customers_to_create:
                with transaction.atomic():
                    Customer.objects.bulk_create(customers_to_create, batch_size=100)
                    self.stdout.write(
                        self.style.SUCCESS(
                            f"Successfully created {len(customers_to_create)} customers"
                        )
                    )

            if skipped > 0:
                self.stdout.write(
                    self.style.WARNING(
                        f"Skipped {skipped} customers (already exist in database)"
                    )
                )

            # Display summary
            total_customers = Customer.objects.count()
            self.stdout.write(
                self.style.SUCCESS(f"\nTotal customers in database: {total_customers}")
            )

        except FileNotFoundError:
            self.stdout.write(self.style.ERROR(f"File not found: {file_path}"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error loading data: {str(e)}"))
