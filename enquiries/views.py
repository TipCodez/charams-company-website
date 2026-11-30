from ipaddress import ip_address

from django.conf import settings

from django.db import transaction
from django.shortcuts import redirect, render
from django.utils import timezone
from django.utils.crypto import salted_hmac
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from core.context import site_context, whatsapp_link
from enquiries.forms import QuotationForm, QuoteItems
from enquiries.models import QuotationItem, QuotationThrottle
from products.models import Product


def allow_attempt(request):
    now = timezone.now()
    window = now.replace(minute=(now.minute // 10) * 10, second=0, microsecond=0)
    remote = request.META.get("REMOTE_ADDR", "")
    forwarded = request.META.get("HTTP_X_REAL_IP", "") if settings.TRUST_PROXY else ""
    try:
        ip = str(ip_address(forwarded or remote))
    except ValueError:
        ip = "unknown"
    fingerprint = salted_hmac("quotation-throttle", ip, algorithm="sha256").hexdigest()
    with transaction.atomic():
        bucket, _ = QuotationThrottle.objects.select_for_update().get_or_create(
            fingerprint=fingerprint, window=window,
        )
        if bucket.count >= 10:
            return False
        bucket.count += 1
        bucket.save(update_fields=["count"])
    return True


@never_cache
@require_http_methods(["GET", "POST"])
def quote(request):
    products = Product.objects.public()
    if request.method == "POST":
        if not allow_attempt(request):
            response = render(request, "rate_limit.html", status=429)
            response["Retry-After"] = "600"
            return response
        form = QuotationForm(request.POST)
        items = QuoteItems(request.POST, form_kwargs={"products": products})
        valid_form, valid_items = form.is_valid(), items.is_valid()
        if valid_form and valid_items:
            lines = [line.cleaned_data for line in items if line.cleaned_data.get("product") and not line.cleaned_data.get("DELETE")]
            product_ids = [line["product"].pk for line in lines]
            with transaction.atomic():
                current = {
                    product.pk: product for product in products.filter(pk__in=product_ids)
                    .order_by("pk").select_for_update()
                }
                if len(current) == len(lines):
                    quotation = form.save()
                    QuotationItem.objects.bulk_create([
                        QuotationItem(
                            quotation=quotation, product=current[line["product"].pk],
                            product_name=current[line["product"].pk].name,
                            selling_unit=current[line["product"].pk].selling_unit,
                            quantity=line["quantity"], customer_notes=line["customer_notes"],
                        )
                        for line in lines
                    ])
                    request.session["quote_reference"] = quotation.reference_number
                    return redirect("quote_received")
                form.add_error(None, "One of the products changed. Review your selection and try again.")
    else:
        form = QuotationForm()
        slug = request.GET.get("product", "")[:160]
        selected = products.filter(slug=slug).first() if slug else None
        initial = [{"product": selected.pk, "quantity": 1}] if selected else []
        items = QuoteItems(initial=initial, form_kwargs={"products": products})
    return render(request, "quote.html", {"form": form, "items": items, "has_products": products.exists()})


@never_cache
def received(request):
    reference = request.session.get("quote_reference")
    if not reference:
        return redirect("quote")
    company = site_context(request)["company"]
    return render(request, "received.html", {
        "reference": reference,
        "quote_whatsapp": whatsapp_link(company.whatsapp, f"Hello CHARAMS, I am following up on {reference}."),
    })
