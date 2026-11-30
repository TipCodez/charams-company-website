from django.contrib import admin

from enquiries.models import QuotationItem, QuotationRequest


class QuotationItemInline(admin.TabularInline):
    model = QuotationItem
    fields = ("product_name", "selling_unit", "quantity", "customer_notes")
    readonly_fields = fields
    can_delete = False
    extra = 0

    def has_add_permission(self, request, obj=None):
        return False

    def has_view_permission(self, request, obj=None):
        return request.user.has_perm("enquiries.view_quotationrequest")

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(QuotationRequest)
class QuotationAdmin(admin.ModelAdmin):
    list_display = ("reference_number", "customer_name", "status", "preferred_contact_method", "created_at")
    list_filter = ("status", "preferred_contact_method")
    search_fields = ("reference_number", "customer_name", "phone", "email")
    date_hierarchy = "created_at"
    readonly_fields = (
        "reference_number", "customer_name", "phone", "email", "message",
        "preferred_contact_method", "created_at", "updated_at",
    )
    inlines = [QuotationItemInline]

    def has_add_permission(self, request):
        return False
