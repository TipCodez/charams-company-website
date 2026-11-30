from django.conf import settings


def absolute_url(request, path="/"):
    """Return a stable absolute URL for public metadata."""
    if not path:
        return ""
    if path.startswith(("http://", "https://")):
        return path
    if settings.SITE_URL:
        return f"{settings.SITE_URL}{path}"
    return request.build_absolute_uri(path)


def organization_schema(request, company):
    schema = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "@id": f"{absolute_url(request)}#organization",
        "name": company.name,
        "url": absolute_url(request),
        "address": {
            "@type": "PostalAddress",
            "addressLocality": "Sunyani",
            "addressCountry": "GH",
        },
    }
    if company.logo:
        schema["logo"] = absolute_url(request, company.logo.url)
    if company.phone:
        schema["telephone"] = company.phone
    if company.email:
        schema["email"] = company.email
    if company.maps_link:
        schema["hasMap"] = company.maps_link
    same_as = [url for url in (company.facebook, company.instagram) if url]
    if same_as:
        schema["sameAs"] = same_as
    return schema


def website_schema(request, company):
    return {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "@id": f"{absolute_url(request)}#website",
        "url": absolute_url(request),
        "name": company.name,
        "publisher": {"@id": f"{absolute_url(request)}#organization"},
    }


def product_schema(request, product, company):
    schema = {
        "@context": "https://schema.org",
        "@type": "Product",
        "@id": f"{absolute_url(request, product.get_absolute_url())}#product",
        "url": absolute_url(request, product.get_absolute_url()),
        "name": product.name,
        "description": product.short_description or product.description,
        "category": f"{product.category.store.name} / {product.category.name}",
        "brand": {"@type": "Organization", "name": company.name},
    }
    images = []
    if product.image:
        images.append(absolute_url(request, product.image.url))
    images.extend(absolute_url(request, image.image.url) for image in product.gallery.all())
    if images:
        schema["image"] = images
    if product.price is not None:
        availability = {
            product.Availability.IN_STOCK: "https://schema.org/InStock",
            product.Availability.OUT_OF_STOCK: "https://schema.org/OutOfStock",
            product.Availability.CONTACT: "https://schema.org/LimitedAvailability",
        }[product.availability]
        schema["offers"] = {
            "@type": "Offer",
            "url": absolute_url(request, product.get_absolute_url()),
            "priceCurrency": product.currency,
            "price": str(product.price),
            "availability": availability,
            "seller": {"@id": f"{absolute_url(request)}#organization"},
        }
    return schema


def product_breadcrumb_schema(request, product):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": 1,
                "name": "Our Stores",
                "item": absolute_url(request, "/stores/"),
            },
            {
                "@type": "ListItem",
                "position": 2,
                "name": product.category.store.name,
                "item": absolute_url(request, product.category.store.get_absolute_url()),
            },
            {
                "@type": "ListItem",
                "position": 3,
                "name": product.name,
                "item": absolute_url(request, product.get_absolute_url()),
            },
        ],
    }
