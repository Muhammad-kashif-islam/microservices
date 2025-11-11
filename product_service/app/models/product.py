from tortoise import fields
from tortoise.models import Model

class Product(Model):
    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=255, unique=True)
    price = fields.DecimalField(max_digits=10, decimal_places=2)
    description = fields.TextField(null=True)
    in_stock = fields.BooleanField(default=True)
    quantity = fields.IntField(default=0)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)

    class Meta:
        table = "product"
        ordering = ["name"]
