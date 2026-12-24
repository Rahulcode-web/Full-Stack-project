
from django import forms
from .models import Product


class ProductForm(forms.ModelForm):

    class Meta:
        model = Product

        fields = [
            'name',
            'description',
            'price',
            'image',
            'image_file',
            'stock',
            'category'
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4
            }),

            'price': forms.NumberInput(attrs={
                'class': 'form-control'
            }),

            'image': forms.URLInput(attrs={
                'class': 'form-control'
            }),

            'stock': forms.NumberInput(attrs={
                'class': 'form-control'
            }),

            'category': forms.TextInput(attrs={
                'class': 'form-control'
            }),
        }
