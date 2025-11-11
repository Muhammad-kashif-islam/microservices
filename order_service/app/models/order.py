from tortoise import fields
from tortoise.models import Model

class Order(Model):
    id = fields.IntField(pk=True)
    user_phone = fields.CharField(max_length=20)  # Reference via phone (JWT)
    total_amount = fields.DecimalField(max_digits=10, decimal_places=2)
    status = fields.CharField(max_length=20, default="pending")  # pending, shipped, delivered, canceled
    created_at = fields.DatetimeField(auto_now_add=True)

    class Meta:
        table = "orders"

class OrderItem(Model):
    id = fields.IntField(pk=True)
    order = fields.ForeignKeyField("models.Order", related_name="items")
    product_id = fields.IntField()
    product_name = fields.CharField(max_length=255)
    quantity = fields.IntField()
    price = fields.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        table = "order_items"
