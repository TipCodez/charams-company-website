from pathlib import Path
from uuid import uuid4

from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models
from PIL import Image

phone_validator = RegexValidator(
    r"^\+?[0-9][0-9 ()-]{6,19}$", "Enter a valid telephone number."
)
whatsapp_validator = RegexValidator(
    r"^[1-9][0-9]{7,14}$", "Use international format with digits only, including the country code."
)


def image_path(instance, filename):
    suffix = Path(filename).suffix.lower()
    return f"{instance._meta.model_name}/{uuid4().hex}{suffix}"


def validate_image(file):
    if file.size > 5 * 1024 * 1024:
        raise ValidationError("Upload an image smaller than 5 MB.")
    formats = {".jpg": "JPEG", ".jpeg": "JPEG", ".png": "PNG", ".webp": "WEBP"}
    try:
        with Image.open(file) as image:
            if formats.get(Path(file.name).suffix.lower()) != image.format:
                raise ValidationError("Use a JPEG, PNG or WebP image with the matching extension.")
            if image.width * image.height > 20_000_000:
                raise ValidationError("Use an image with at most 20 megapixels.")
            image.verify()
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as exc:
        raise ValidationError("Upload a valid image.") from exc
    finally:
        file.seek(0)


class Timestamped(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


def upload_image(**kwargs):
    return models.ImageField(upload_to=image_path, validators=[validate_image], blank=True, **kwargs)


class CompanyInformation(Timestamped):
    name = models.CharField(max_length=120, default="CHARAMS COMPANY LIMITED")
    logo = upload_image()
    address = models.CharField(max_length=250, default="Sunyani, Ghana")
    phone = models.CharField(max_length=22, blank=True, validators=[phone_validator])
    whatsapp = models.CharField(max_length=15, blank=True, validators=[whatsapp_validator])
    email = models.EmailField(blank=True)
    about = models.TextField(default=(
        "CHARAMS COMPANY LIMITED brings together four stores in Sunyani, Ghana. "
        "Browse timber, electrical products, meat products and plumbing materials, "
        "then tell us what you need through our shared quotation form."
    ))
    selling_points = models.TextField(default=(
        "Four specialist stores\nOne quotation for several products\nProduct availability at a glance"
    ), help_text="Enter one point per line.")
    facebook = models.URLField(blank=True)
    instagram = models.URLField(blank=True)
    maps_link = models.URLField(blank=True)

    class Meta:
        verbose_name_plural = "Company information"
        constraints = [models.CheckConstraint(condition=models.Q(id=1), name="one_company_profile")]

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name
