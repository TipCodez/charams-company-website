from django.db import models
from django.urls import reverse

from core.models import Timestamped, upload_image


class Store(Timestamped):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    banner_image = upload_image()
    image = upload_image()
    is_active = models.BooleanField(default=True, db_index=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "name", "pk"]

    def get_absolute_url(self):
        return reverse("store", args=[self.slug])

    def __str__(self):
        return self.name


class Category(Timestamped):
    store = models.ForeignKey(Store, on_delete=models.PROTECT, related_name="categories")
    name = models.CharField(max_length=100)
    slug = models.SlugField()
    description = models.TextField(blank=True)
    image = upload_image()
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name", "pk"]
        verbose_name_plural = "Categories"
        constraints = [
            models.UniqueConstraint(fields=["store", "slug"], name="unique_category_per_store"),
        ]

    def __str__(self):
        return f"{self.store} / {self.name}"
