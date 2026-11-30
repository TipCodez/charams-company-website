from decimal import Decimal
from uuid import uuid4

from django.core.validators import MinValueValidator
from django.db import models

from core.models import Timestamped, phone_validator


def quote_reference():
    return f"CH-{uuid4().hex.upper()}"


class QuotationRequest(Timestamped):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        REVIEWED = "reviewed", "Reviewed"
        SENT = "sent", "Quotation Sent"
        ACCEPTED = "accepted", "Accepted"
        REJECTED = "rejected", "Rejected"
        COMPLETED = "completed", "Completed"

    class Contact(models.TextChoices):
        PHONE = "phone", "Phone"
        WHATSAPP = "whatsapp", "WhatsApp"
        EMAIL = "email", "Email"

    reference_number = models.CharField(max_length=35, unique=True, default=quote_reference, editable=False)
    customer_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=22, validators=[phone_validator])
    email = models.EmailField(blank=True)
    message = models.TextField(max_length=2000, blank=True)
    preferred_contact_method = models.CharField(max_length=10, choices=Contact.choices)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING, db_index=True)
    internal_notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at", "-pk"]

    def __str__(self):
        return self.reference_number


class QuotationItem(models.Model):
    quotation = models.ForeignKey(QuotationRequest, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey("products.Product", on_delete=models.SET_NULL, null=True, blank=True)
    product_name = models.CharField(max_length=150)
    selling_unit = models.CharField(max_length=40)
    quantity = models.DecimalField(max_digits=9, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])
    customer_notes = models.CharField(max_length=250, blank=True)

    class Meta:
        ordering = ["pk"]
        constraints = [
            models.CheckConstraint(condition=models.Q(quantity__gt=0), name="quote_positive_quantity"),
            models.UniqueConstraint(fields=["quotation", "product"], name="quote_product_once"),
        ]

    def __str__(self):
        return f"{self.product_name} × {self.quantity}"


class QuotationThrottle(models.Model):
    fingerprint = models.CharField(max_length=64)
    window = models.DateTimeField(db_index=True)
    count = models.PositiveSmallIntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["fingerprint", "window"], name="unique_quote_throttle_window"),
        ]
