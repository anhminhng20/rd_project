import csv
import io
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render
from django.http import JsonResponse
from api.models import Product, Customer, Employee


@staff_member_required
def import_csv_view(request):
    if request.method == "POST" and request.FILES.get("csv_file"):
        csv_file = request.FILES["csv_file"]
        model_choice = request.POST.get("model_choice")

        if not csv_file.name.endswith(".csv"):
            return JsonResponse(
                {"success": False, "message": "Please upload a valid CSV file."},
                status=400,
            )

        try:
            # Read the CSV file
            decoded_file = csv_file.read().decode("utf-8")
            io_string = io.StringIO(decoded_file)
            reader = csv.DictReader(io_string)

            # Import based on model choice
            imported_count = 0
            errors = []

            if model_choice == "product":
                for row in reader:
                    try:
                        Product.objects.update_or_create(  # type: ignore
                            product_id=row["product_id"],
                            defaults={
                                "category": row["category"],
                                "sub_category": row["sub_category"],
                                "product_name": row["product_name"],
                                "price": row["price"],
                            },
                        )
                        imported_count += 1
                    except Exception as e:
                        errors.append(f"Row error: {str(e)}")

            elif model_choice == "customer":
                for row in reader:
                    try:
                        Customer.objects.update_or_create(  # type: ignore
                            customer_id=row["customer_id"],
                            defaults={
                                "customer_name": row["customer_name"],
                                "country": row.get("country", ""),
                                "city": row.get("city", ""),
                                "state": row.get("state", ""),
                                "postal_code": row.get("postal_code", "0"),
                                "region": row.get("region", ""),
                            },
                        )
                        imported_count += 1
                    except Exception as e:
                        errors.append(f"Row error: {str(e)}")

            elif model_choice == "employee":
                for row in reader:
                    try:
                        Employee.objects.update_or_create(  # type: ignore
                            employee_id=row["employee_id"],
                            defaults={
                                "sales_person": row["sales_person"],
                                "segment_group": row.get("segment_group", ""),
                            },
                        )
                        imported_count += 1
                    except Exception as e:
                        errors.append(f"Row error: {str(e)}")

            else:
                return JsonResponse(
                    {"success": False, "message": "Invalid model choice."}, status=400
                )

            if errors:
                error_message = f"Imported {imported_count} records with {len(errors)} errors: {'; '.join(errors[:5])}"
                return JsonResponse({"success": False, "message": error_message})

            return JsonResponse(
                {
                    "success": True,
                    "message": f"Successfully imported {imported_count} {model_choice} records!",
                }
            )

        except Exception as e:
            return JsonResponse(
                {"success": False, "message": f"Error processing file: {str(e)}"},
                status=500,
            )

    return render(request, "admin/import_csv.html")
