from decimal import Decimal

from django.core.validators import MinValueValidator, RegexValidator
from django.db import models
from django.urls import reverse

from core.models import Timestamped, upload_image


class ProductQuerySet(models.QuerySet):
    def public(self):
        return self.filter(
            is_active=True, category__is_active=True, category__store__is_active=True,
        ).select_related("category__store")


class Product(Timestamped):
    class Availability(models.TextChoices):
        IN_STOCK = "in_stock", "In stock"
        CONTACT = "contact", "Check availability"
        OUT_OF_STOCK = "out_of_stock", "Out of stock"

    category = models.ForeignKey("stores.Category", on_delete=models.PROTECT, related_name="products")
    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=160, unique=True)
    short_description = models.CharField(max_length=240)
    description = models.TextField()
    image = upload_image()
    price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True,
                                validators=[MinValueValidator(Decimal("0"))])
    currency = models.CharField(max_length=3, default="GHS",
                                validators=[RegexValidator(r"^[A-Z]{3}$", "Use a three-letter uppercase currency code.")])
    selling_unit = models.CharField(max_length=40, default="piece")
    availability = models.CharField(max_length=16, choices=Availability.choices,
                                    default=Availability.CONTACT, db_index=True)
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=False)

    objects = ProductQuerySet.as_manager()

    class Meta:
        ordering = ["name", "pk"]
        indexes = [models.Index(fields=["is_active", "is_featured"], name="product_visibility_featured")]
        constraints = [models.CheckConstraint(condition=models.Q(price__gte=0), name="product_nonnegative_price")]

    def get_absolute_url(self):
        return reverse("product", args=[self.slug])

    def __str__(self):
        return self.name


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="gallery")
    image = upload_image()
    alt_text = models.CharField(max_length=150)
    display_order = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["display_order", "pk"]
        constraints = [models.CheckConstraint(condition=~models.Q(image=""), name="gallery_requires_image")]

    def __str__(self):
        return self.alt_text

    def clean(self):
        from django.core.exceptions import ValidationError

        if not self.image:
            raise ValidationError({"image": "Select an image."})
