from django.db import models


class Employee(models.Model):
    class Meta:
        db_table = "employee"
        verbose_name = "Employee"
        verbose_name_plural = "Employees"
        ordering = ["employee_id"]

    SEGMENT_CHOICES = [
        ("Consumer", "Consumer"),
        ("Corporate", "Corporate"),
        ("Home Office", "Home Office"),
    ]

    employee_id = models.CharField(
        max_length=20,
        unique=True,
        db_index=True,
        help_text="Unique employee identifier (e.g., CM-11935)",
    )
    sales_person = models.CharField(
        max_length=100,
        help_text="Full name of the sales person",
    )
    segment_group = models.CharField(
        max_length=50,
        choices=SEGMENT_CHOICES,
        db_index=True,
        help_text="Business segment group (Consumer, Corporate, Home Office)",
    )

    def __str__(self):
        return f"{self.sales_person} ({self.employee_id})"

    def __repr__(self):
        return f"<Employee: {self.employee_id} - {self.sales_person} - {self.segment_group}>"
