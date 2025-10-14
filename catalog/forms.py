from django import forms
from .models import Product, Category


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name", "slug", "description"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Название категории"}),
            "slug": forms.TextInput(attrs={"placeholder": "slug-название"}),
            "description": forms.Textarea(attrs={"rows": 3, "placeholder": "Описание категории"}),
        }


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ["category", "name", "slug", "description", "price", "image", "stock"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Название товара"}),
            "slug": forms.TextInput(attrs={"placeholder": "slug-название"}),
            "description": forms.Textarea(attrs={"rows": 4, "placeholder": "Описание товара"}),
            "price": forms.NumberInput(attrs={"min": 0}),
            "stock": forms.NumberInput(attrs={"min": 0}),
        }
