from django.contrib import admin
from django.utils.html import format_html

from core.models import CompanyInformation

admin.site.site_header = "CHARAMS Company Administration"
admin.site.site_title = "CHARAMS Admin"
admin.site.index_title = "Manage stores and enquiries"


def image_preview(obj):
    if obj and obj.image:
        return format_html('<img src="{}" alt="" width="90" style="object-fit:contain">', obj.image.url)
    return "—"


@admin.display(description="Current logo")
def logo_preview(obj):
    if obj and obj.logo:
        return format_html(
            '<img src="{}" alt="Current company logo" width="180" height="70" '
            'style="object-fit:contain;object-position:left center">',
            obj.logo.url,
        )
    return "No logo uploaded"


@admin.register(CompanyInformation)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "whatsapp", "email", "updated_at")
    readonly_fields = (logo_preview, "updated_at")
    fieldsets = (
        ("Company profile", {
            "fields": ("name", "logo", logo_preview, "address", "about", "selling_points"),
        }),
        ("Contact details", {
            "fields": ("phone", "whatsapp", "email", "maps_link"),
            "description": (
                "These public details update the website immediately. Enter WhatsApp as digits only "
                "with the country code, for example 233XXXXXXXXX."
            ),
        }),
        ("Social media", {
            "fields": ("facebook", "instagram"),
        }),
        ("Record information", {
            "fields": ("updated_at",),
            "classes": ("collapse",),
        }),
    )

    def has_add_permission(self, request):
        return super().has_add_permission(request) and not CompanyInformation.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
