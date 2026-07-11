from django import forms
from foods.models import FoodItems, CustomizeOptions


class AddFoodForm(forms.ModelForm):
    class Meta:
        model = FoodItems
        fields = "__all__"

class NewFoodForm(forms.ModelForm):
    class Meta:
        model = FoodItems
        fields = ['name', 'price', 'rating', 'categories', 'description', 'food_img']


class CustomizeForm(forms.ModelForm):
    class Meta:
        model = CustomizeOptions
        fields = ['size', 'base', 'toppings', 'sauce']