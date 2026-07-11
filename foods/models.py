from django.db import models



# Create your models here.
class FoodItems(models.Model):
    CATEGORY_CHOICES = [
        ('Desserts', 'Desserts'),
        ('Snacks', 'Snacks'),
        ('Fried', 'Fried'),
        ('pizza', 'pizza'),
        ('burger', 'burger'),
        ('beverages', 'beverages'),
        ('Others', 'Others'),
    ]
    
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    rating = models.FloatField()
    categories = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='Others')
    description = models.TextField(blank=True, null=True)
    food_img = models.ImageField(upload_to='foodimg/', null=True, blank=True)

size_chart = [
    ('regular', 'regular', '0.00'),
    ('medium', 'medium', '75.00'),
    ('large', 'large', '150.00'),
]

base_type = [
    ('maida', 'maida', '0.00'),
    ('wheat', 'wheat', '20.00'),
    ('cheese burst', 'cheese burst', '60.00'),
]

food_toppings = [
    ('capsicum', 'capsicum', '20.00'),
    ('onion', 'onion', '15.00'),
    ('tomato', 'tomato', '15.00'),
    ('mushroom', 'mushroom', '35.00'),
    ('jalapeno', 'jalapeno', '25.00'),
    ('black olives', 'black olives', '45.00'),
    ('corn', 'corn', '25.00'),
    ('paneer', 'paneer', '55.00'),
    ('chicken', 'chicken', '70.00'),
    ('bbq chicken', 'bbq chicken', '90.00'),
]


sauce_choices = [
    ('tomato sauce', 'tomato sauce', '0.00'),
    ('barbecue sauce', 'barbecue sauce', '15.00'),
    ('pesto sauce', 'pesto sauce', '25.00'),
    ('white sauce', 'white sauce', '20.00'),
]

class SizeChart(models.Model):
    size_type = models.CharField(max_length=50)
    size_in_cm = models.FloatField()
    price = models.DecimalField(max_digits=6, decimal_places=2)

class BaseType(models.Model):
    base_name = models.CharField(max_length=100)
    price = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=0.00
    )
    base_img = models.ImageField(upload_to='basetypeimg/', null=True, blank=True)


class Toppings(models.Model):
    name = models.CharField(max_length=100)
    qty = models.IntegerField()
    price = models.DecimalField(max_digits=6, decimal_places=2)
    topping_img = models.ImageField(upload_to='toppingsimg/', null=True, blank=True)

class Sauce(models.Model):
    sauce_name = models.CharField(max_length=100)
    sauce_img = models.ImageField(upload_to='sauceimg/', null=True, blank=True)
    price = models.DecimalField(max_digits=6, decimal_places=2)


class CustomizeOptions(models.Model):
    size = models.ForeignKey(SizeChart, on_delete=models.CASCADE)
    base = models.ForeignKey(BaseType, on_delete=models.CASCADE)
    toppings = models.ManyToManyField(Toppings)
    sauce = models.ForeignKey(Sauce, on_delete=models.CASCADE)

class cartItems(models.Model):
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    rating = models.FloatField()
    qty = models.IntegerField(default=1)
    food_img = models.ImageField(upload_to='cartitemsimg/', null=True, blank=True)

import uuid
from django.utils import timezone
import json

class order_details(models.Model):
    order_id = models.CharField(max_length=100, default=uuid.uuid4, unique=True, editable=False)
    order_date = models.DateTimeField(default=timezone.now)
    items = models.JSONField(default=list)  # Store cart items as JSON
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    def __str__(self):
        return f"Order {self.order_id}"
    
    class Meta:
        ordering = ['-order_date']