from django.core.management.base import BaseCommand
from django.db import transaction
import pandas as pd
from api.models import Employee


class Command(BaseCommand):
    help = "Load employee data from Employee_list.xlsx into the database"

    def add_arguments(self, parser):
        parser.add_argument(
            "--file",
            type=str,
            default="data/Employee_list.xlsx",
            help="Path to the Excel file (default: data/Employee_list.xlsx)",
        )
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Clear existing employee data before loading",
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
                deleted_count = Employee.objects.all().delete()[0]
                self.stdout.write(
                    self.style.WARNING(f"Deleted {deleted_count} existing employees")
                )

            # Load data into database
            employees_to_create = []
            skipped = 0

            for _, row in df.iterrows():
                # Check if employee already exists
                if Employee.objects.filter(employee_id=row["Employee ID"]).exists():
                    skipped += 1
                    continue

                employee = Employee(
                    employee_id=row["Employee ID"],
                    sales_person=row["Sales person"],
                    segment_group=row["Segment - Group"],
                )
                employees_to_create.append(employee)

            # Bulk create for better performance
            if employees_to_create:
                with transaction.atomic():
                    Employee.objects.bulk_create(employees_to_create, batch_size=100)
                    self.stdout.write(
                        self.style.SUCCESS(
                            f"Successfully created {len(employees_to_create)} employees"
                        )
                    )

            if skipped > 0:
                self.stdout.write(
                    self.style.WARNING(
                        f"Skipped {skipped} employees (already exist in database)"
                    )
                )

            # Display summary
            total_employees = Employee.objects.count()
            self.stdout.write(
                self.style.SUCCESS(f"\nTotal employees in database: {total_employees}")
            )

            # Show breakdown by segment
            self.stdout.write("\nEmployees by segment:")
            for segment in ["Consumer", "Corporate", "Home Office"]:
                count = Employee.objects.filter(segment_group=segment).count()
                self.stdout.write(f"  {segment}: {count} employees")

        except FileNotFoundError:
            self.stdout.write(self.style.ERROR(f"File not found: {file_path}"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error loading data: {str(e)}"))
