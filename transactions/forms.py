from django import forms
from .models import Category, Transaction


class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = (
            "title", "amount", "transaction_type", "category", "date",
            "payment_method", "description",
        )
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "amount": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "min": "0.01"}),
            "transaction_type": forms.Select(attrs={"class": "form-select"}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "payment_method": forms.Select(attrs={"class": "form-select"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        selected_type = self.data.get("transaction_type") if self.is_bound else None
        if not selected_type and self.instance.pk:
            selected_type = self.instance.transaction_type
        if selected_type:
            self.fields["category"].queryset = Category.objects.filter(category_type=selected_type)

    def clean(self):
        cleaned = super().clean()
        transaction_type = cleaned.get("transaction_type")
        category = cleaned.get("category")
        if category and category.category_type != transaction_type:
            self.add_error("category", "The selected category must match the transaction type.")
        return cleaned
