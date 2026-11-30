from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import reverse

from products.models import Product


def home(request):
    return render(request, "home.html", {"featured": Product.objects.public().filter(is_featured=True)[:8]})


def about(request):
    return render(request, "about.html")


def contact(request):
    return render(request, "contact.html")


def robots(request):
    origin = settings.SITE_URL or request.build_absolute_uri("/")[:-1]
    return HttpResponse(
        f"User-agent: *\nDisallow: /admin/\nDisallow: /quote/\nSitemap: {origin}/sitemap.xml\n",
        content_type="text/plain",
    )
