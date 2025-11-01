from django.db import models


class Product(models.Model):
    class Meta:
        db_table = "product"

    name = models.CharField(
        max_length=1000,
    )
    description = models.TextField(
        null=True,
        blank=True,
    )
