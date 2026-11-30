from decimal import Decimal

from django import forms
from django.forms import BaseFormSet, formset_factory

from enquiries.models import QuotationRequest
from products.models import Product


class QuotationForm(forms.ModelForm):
    website = forms.CharField(required=False, widget=forms.HiddenInput)

    class Meta:
        model = QuotationRequest
        fields = ["customer_name", "phone", "email", "preferred_contact_method", "message"]
        labels = {"customer_name": "Full name", "email": "Email address"}
        widgets = {"message": forms.Textarea(attrs={"rows": 4})}

    def clean(self):
        data = super().clean()
        if data.get("preferred_contact_method") == QuotationRequest.Contact.EMAIL and not data.get("email"):
            self.add_error("email", "Enter your email address to be contacted by email.")
        if data.get("website"):
            raise forms.ValidationError("Please try submitting the form again.")
        return data


class QuoteItemForm(forms.Form):
    product = forms.ModelChoiceField(queryset=Product.objects.none())
    quantity = forms.DecimalField(min_value=Decimal("0.01"), max_digits=9, decimal_places=2)
    customer_notes = forms.CharField(max_length=250, required=False, label="Product notes")

    def __init__(self, *args, products, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["product"].queryset = products
        self.fields["product"].label_from_instance = lambda product: (
            f"{product.name} · {product.category.store.name} · per {product.selling_unit}"
        )


class BaseQuoteItems(BaseFormSet):
    def clean(self):
        if any(self.errors):
            return
        selected = set()
        for form in self.forms:
            if form.cleaned_data.get("DELETE"):
                continue
            product = form.cleaned_data.get("product")
            if product:
                if product.pk in selected:
                    form.add_error("product", "Choose this product only once and combine the quantities.")
                selected.add(product.pk)


QuoteItems = formset_factory(
    QuoteItemForm, formset=BaseQuoteItems, extra=0, min_num=1, validate_min=True,
    max_num=20, validate_max=True, absolute_max=20, can_delete=True,
)
