from decimal import Decimal
from django.db import models
from django.contrib.auth import get_user_model
from catalog.models import Product

User = get_user_model()

# ✅ Статусы заказа
ORDER_STATUS = [
    ('new', 'Новый'),
    ('processing', 'В обработке'),
    ('shipped', 'Отправлен'),
    ('completed', 'Завершён'),
    ('cancelled', 'Отменён'),
]


class Cart(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cart')

    def __str__(self):
        return f"Корзина {self.user.username}"

    def get_total_price(self):
        return sum(item.get_total_price() for item in self.items.all())


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ('cart', 'product')

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"

    def get_total_price(self):
        return self.product.price * self.quantity


class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    status = models.CharField(max_length=20, choices=ORDER_STATUS, default='new')
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    promocode = models.CharField(max_length=50, blank=True, null=True)
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    def __str__(self):
        return f"Заказ #{self.id} — {self.user.username}"

    def get_total_price(self):
        total = sum(item.total_price() for item in self.items.all())
        if self.discount_percent > 0:
            total -= total * (self.discount_percent / Decimal(100))
        return total


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.product.name if self.product else 'Удалённый товар'} x {self.quantity}"

    def total_price(self):
        return self.price * self.quantity
