from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from products.models import Product
from stores.models import Store


class PageSitemap(Sitemap):
    def items(self):
        return ["home", "about", "stores", "products", "contact"]

    def location(self, item):
        return reverse(item)


class StoreSitemap(Sitemap):
    def items(self):
        return Store.objects.filter(is_active=True)


class ProductSitemap(Sitemap):
    def items(self):
        return Product.objects.public()

    def lastmod(self, item):
        return item.updated_at
