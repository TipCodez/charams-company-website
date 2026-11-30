from django.contrib import admin

from core.admin import image_preview
from stores.models import Category, Store


@admin.register(Store)
class StoreAdmin(admin.ModelAdmin):
    list_display = ("name", "display_order", "is_active", "updated_at")
    list_filter = ("is_active",)
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = (image_preview, "created_at", "updated_at")


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "store", "is_active")
    list_filter = ("store", "is_active")
    list_select_related = ("store",)
    search_fields = ("name", "store__name")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = (image_preview, "created_at", "updated_at")
