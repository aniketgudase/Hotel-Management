from django.contrib import admin
from foods.models import FoodItems, order_details

# Register your models here.
admin.site.register(FoodItems)
admin.site.register(order_details)