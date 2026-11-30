from urllib.parse import urlencode

from django.conf import settings

from core.models import CompanyInformation
from core.seo import organization_schema, website_schema
from stores.models import Store


def whatsapp_link(number, message):
    return f"https://wa.me/{number}?{urlencode({'text': message})}" if number else ""


def site_context(request):
    company = getattr(request, "company_profile", None)
    if company is None:
        company = request.company_profile = CompanyInformation.objects.first() or CompanyInformation()
    context = {
        "company": company,
        "nav_stores": Store.objects.filter(is_active=True),
        "canonical": f"{settings.SITE_URL}{request.path}" if settings.SITE_URL else "",
        "general_whatsapp": whatsapp_link(company.whatsapp, "Hello CHARAMS, I would like to make an enquiry."),
        "organization_schema": organization_schema(request, company),
    }
    if request.resolver_match and request.resolver_match.url_name == "home":
        context["website_schema"] = website_schema(request, company)
    return context
