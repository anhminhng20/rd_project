"""
Management command to load sales data from Data-Dashboard.xlsx

Usage:
    python manage.py load_sales

This command will:
1. Read data from Data-Dashboard.xlsx (first sheet)
2. Create Order records for unique orders
3. Create OrderItem records for each line item
"""

import pandas as pd
from django.core.management.base import BaseCommand
from django.db import transaction
from api.models import Order, OrderItem, Customer, Employee, Product


class Command(BaseCommand):
    help = "Load sales data from Data-Dashboard.xlsx into Order and OrderItem tables"

    def add_arguments(self, parser):
        parser.add_argument(
            "--file",
            type=str,
            default="/app/data/Data-Dashboard.xlsx",
            help="Path to the Excel file (default: /app/data/Data-Dashboard.xlsx)",
        )
        parser.add_argument(
            "--sheet",
            type=str,
            default="Trang tính3",
            help="Sheet name to read (default: Trang tính3)",
        )
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Clear existing orders and order items before import",
        )

    def handle(self, *args, **options):
        file_path = options["file"]
        sheet_name = options["sheet"]
        clear_data = options["clear"]

        self.stdout.write(self.style.NOTICE(f"Reading data from {file_path}..."))

        try:
            # Read Excel file
            df = pd.read_excel(file_path, sheet_name=sheet_name)
            self.stdout.write(
                self.style.SUCCESS(f"Loaded {len(df)} rows from sheet '{sheet_name}'")
            )

            # Clear existing data if requested
            if clear_data:
                self.stdout.write(self.style.WARNING("Clearing existing data..."))
                OrderItem.objects.all().delete()
                Order.objects.all().delete()
                self.stdout.write(self.style.SUCCESS("Existing data cleared"))

            # Start transaction
            with transaction.atomic():
                self._import_orders(df)
                self._import_order_items(df)

            self.stdout.write(self.style.SUCCESS("Sales data imported successfully!"))

        except FileNotFoundError:
            self.stdout.write(self.style.ERROR(f"File not found: {file_path}"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error importing data: {str(e)}"))
            raise

    def _import_orders(self, df):
        """Import unique orders from the dataframe"""
        self.stdout.write(self.style.NOTICE("Importing orders..."))

        # Group by order_id to get unique orders
        order_groups = df.groupby("Order ID").first().reset_index()

        orders_created = 0
        orders_skipped = 0

        for _, row in order_groups.iterrows():
            order_id = row["Order ID"]

            # Check if order already exists
            if Order.objects.filter(order_id=order_id).exists():
                orders_skipped += 1
                continue

            try:
                # Get related objects
                customer = Customer.objects.get(customer_id=row["Customer ID"])
                employee = Employee.objects.get(employee_id=row["Employee ID"])

                # Create order (month, year, month_year are now properties)
                Order.objects.create(
                    order_id=order_id,
                    order_date=pd.to_datetime(row["Order Date"]).date(),
                    customer=customer,
                    employee=employee,
                )
                orders_created += 1

            except Customer.DoesNotExist:
                self.stdout.write(
                    self.style.WARNING(
                        f"Customer {row['Customer ID']} not found for order {order_id}"
                    )
                )
            except Employee.DoesNotExist:
                self.stdout.write(
                    self.style.WARNING(
                        f"Employee {row['Employee ID']} not found for order {order_id}"
                    )
                )
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f"Error creating order {order_id}: {str(e)}")
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Orders: {orders_created} created, {orders_skipped} skipped"
            )
        )

    def _import_order_items(self, df):
        """Import order items from the dataframe"""
        self.stdout.write(self.style.NOTICE("Importing order items..."))

        items_created = 0
        items_skipped = 0

        for _, row in df.iterrows():
            row_id = row["Row ID"]

            # Check if item already exists
            if OrderItem.objects.filter(row_id=row_id).exists():
                items_skipped += 1
                continue

            try:
                # Get related objects
                order = Order.objects.get(order_id=row["Order ID"])
                product = Product.objects.get(product_id=row["Product ID"])

                # Create order item
                OrderItem.objects.create(
                    row_id=row_id,
                    order=order,
                    product=product,
                    sales=row["Sales"],
                    quantity=row["Quantity"],
                    price=row["Price"],
                    discount=row["Discount"],
                    profit=row["Profit"],
                )
                items_created += 1

            except Order.DoesNotExist:
                self.stdout.write(
                    self.style.WARNING(
                        f"Order {row['Order ID']} not found for row {row_id}"
                    )
                )
            except Product.DoesNotExist:
                self.stdout.write(
                    self.style.WARNING(
                        f"Product {row['Product ID']} not found for row {row_id}"
                    )
                )
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f"Error creating order item {row_id}: {str(e)}")
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Order Items: {items_created} created, {items_skipped} skipped"
            )
        )
