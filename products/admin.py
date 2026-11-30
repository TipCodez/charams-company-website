from django.contrib import admin

from core.admin import image_preview
from products.models import Product, ProductImage


class GalleryInline(admin.TabularInline):
    model = ProductImage
    extra = 0
    readonly_fields = (image_preview, "created_at")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "currency", "availability", "is_featured", "is_active")
    list_filter = ("category__store", "category", "availability", "is_featured", "is_active")
    list_select_related = ("category__store",)
    search_fields = ("name", "short_description", "description")
    date_hierarchy = "created_at"
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = (image_preview, "created_at", "updated_at")
    autocomplete_fields = ("category",)
    inlines = [GalleryInline]
