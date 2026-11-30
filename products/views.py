from django.conf import settings
from django.core.paginator import Paginator
from django.db.models import F, Q
from django.shortcuts import get_object_or_404, render

from core.context import site_context, whatsapp_link
from core.seo import absolute_url, product_breadcrumb_schema, product_schema
from products.models import Product
from stores.models import Category, Store

SORT_OPTIONS = {
    "name": ("name", "pk"),
    "newest": ("-created_at", "-pk"),
    "price-low": (F("price").asc(nulls_last=True), "pk"),
    "price-high": (F("price").desc(nulls_last=True), "pk"),
}


def catalogue(request, store_slug=None):
    filters = request.GET
    store = get_object_or_404(Store, slug=store_slug, is_active=True) if store_slug else None
    products = Product.objects.public()
    categories = Category.objects.filter(is_active=True, store__is_active=True).select_related("store")
    store_filter = store.slug if store else filters.get("store", "")[:50]
    query = filters.get("q", "").strip()[:150]
    category = filters.get("category", "")[:19]
    availability = filters.get("availability", "")[:16]
    sort = filters.get("sort", "name")

    if store_filter:
        products = products.filter(category__store__slug=store_filter)
        categories = categories.filter(store__slug=store_filter)
    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(description__icontains=query) | Q(short_description__icontains=query)
        )
    if category.isascii() and category.isdigit() and len(category) <= 18:
        products = products.filter(category_id=int(category))
    if availability in Product.Availability.values:
        products = products.filter(availability=availability)

    page = Paginator(products.order_by(*SORT_OPTIONS.get(sort, SORT_OPTIONS["name"])), 12).get_page(filters.get("page"))
    return render(request, "catalogue.html", {
        "store": store, "categories": categories, "page_obj": page, "query": query,
        "selected_store": store_filter, "selected_category": category,
        "selected_availability": availability, "selected_sort": sort,
        "availability_options": Product.Availability.choices,
    })


def detail(request, slug):
    product = get_object_or_404(Product.objects.public().prefetch_related("gallery"), slug=slug)
    company = site_context(request)["company"]
    page_url = (
        f"{settings.SITE_URL}{product.get_absolute_url()}" if settings.SITE_URL
        else request.build_absolute_uri(product.get_absolute_url())
    )
    return render(request, "product.html", {
        "product": product,
        "product_image_url": absolute_url(request, product.image.url) if product.image else "",
        "product_schema": product_schema(request, product, company),
        "product_breadcrumb_schema": product_breadcrumb_schema(request, product),
        "product_whatsapp": whatsapp_link(
            company.whatsapp, f"Hello CHARAMS, I would like to enquire about {product.name}. {page_url}",
        ),
    })
