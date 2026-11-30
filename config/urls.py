
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.shortcuts import render
from django.urls import path

from core import views as pages
from core.sitemaps import PageSitemap, ProductSitemap, StoreSitemap
from enquiries import views as quotes
from products import views as catalogue


def stores(request):
    return render(request, "stores.html")


def site_map(request):
    return sitemap(
        request, {"pages": PageSitemap, "stores": StoreSitemap, "products": ProductSitemap},
    )


urlpatterns = [
    path("admin/", admin.site.urls),
    path("", pages.home, name="home"),
    path("about/", pages.about, name="about"),
    path("stores/", stores, name="stores"),
    path("stores/<slug:store_slug>/", catalogue.catalogue, name="store"),
    path("products/", catalogue.catalogue, name="products"),
    path("products/<slug:slug>/", catalogue.detail, name="product"),
    path("contact/", pages.contact, name="contact"),
    path("quote/", quotes.quote, name="quote"),
    path("quote/received/", quotes.received, name="quote_received"),
    path("robots.txt", pages.robots, name="robots"),
    path("sitemap.xml", site_map, name="sitemap"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
