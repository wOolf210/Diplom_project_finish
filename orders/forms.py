from django import forms

class CheckoutForm(forms.Form):
    full_name = forms.CharField(max_length=100, label="ФИО")
    address = forms.CharField(widget=forms.Textarea, label="Адрес")
    phone = forms.CharField(max_length=20, label="Телефон")
    promo_code = forms.CharField(max_length=20, required=False, label="Промокод")
