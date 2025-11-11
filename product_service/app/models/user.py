from tortoise import fields
from tortoise.models import Model
from datetime import datetime


class User(Model):
    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=100)
    password = fields.CharField(max_length=128)  # You can adjust length based on your hash
    phone = fields.CharField(max_length=15, unique=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    role = fields.CharField(max_length=50)

    def __str__(self):
        return f"User(name={self.name}, phone={self.phone}, role={self.role})"
