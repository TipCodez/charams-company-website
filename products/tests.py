import json
import re
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import TestCase

from core.models import CompanyInformation
from products.models import Product
from stores.models import Category, Store


class CatalogueTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        timber = Store.objects.create(name="Timber Store", slug="timber")
        pipes = Store.objects.create(name="Plumbing Materials Store", slug="plumbing")
        cls.category = Category.objects.create(name="Boards", slug="boards", store=timber)
        cls.pipes = Category.objects.create(name="Pipes", slug="pipes", store=pipes)
        cls.board = Product.objects.create(
            category=cls.category, name="Oak board", slug="oak", short_description="Smooth untreated board.",
            description="Suitable for furniture.", is_active=True, is_featured=True,
            availability=Product.Availability.IN_STOCK, price=0,
        )
        cls.pipe = Product.objects.create(
            category=cls.pipes, name="PVC pipe", slug="pvc", is_active=True, price=Decimal("40.00"),
        )
        cls.draft = Product.objects.create(category=cls.category, name="Draft board", slug="draft")

    def test_create_and_retrieve(self):
        self.assertEqual(Product.objects.get(slug="oak").category.store.slug, "timber")

    def test_detail_with_fallback_and_whatsapp(self):
        CompanyInformation.objects.create(whatsapp="233200000000")
        response = self.client.get(self.board.get_absolute_url())
        self.assertContains(response, "Oak board")
        self.assertContains(response, "Product image coming soon")
        self.assertContains(response, "GH₵0.00")
        self.assertContains(response, "https://wa.me/233200000000")
        self.assertContains(response, "oak%2F")

    def test_detail_has_product_offer_and_breadcrumb_structured_data(self):
        response = self.client.get(self.board.get_absolute_url())
        payloads = [
            json.loads(value)
            for value in re.findall(
                rb'<script type="application/ld\+json">(.*?)</script>', response.content
            )
        ]
        by_type = {payload["@type"]: payload for payload in payloads}
        self.assertEqual(by_type["Product"]["name"], "Oak board")
        self.assertEqual(by_type["Product"]["offers"]["priceCurrency"], "GHS")
        self.assertEqual(by_type["Product"]["offers"]["availability"], "https://schema.org/InStock")
        self.assertEqual(by_type["BreadcrumbList"]["itemListElement"][-1]["name"], "Oak board")
        self.assertContains(response, '<meta property="og:type" content="product">', html=True)

    def test_store_category_and_availability_filters(self):
        for filters in (
            {"store": "timber"}, {"category": self.category.pk},
            {"availability": Product.Availability.IN_STOCK},
        ):
            with self.subTest(filters=filters):
                response = self.client.get("/products/", filters)
                self.assertContains(response, "Oak board")
                self.assertNotContains(response, "PVC pipe")

    def test_search_name_and_description(self):
        for query in ("oak", "furniture"):
            with self.subTest(query=query):
                response = self.client.get("/products/", {"q": query})
                self.assertContains(response, "Oak board")
                self.assertNotContains(response, "PVC pipe")

    def test_pagination_retains_filters(self):
        for index in range(13):
            Product.objects.create(
                name=f"Test board {index:02}", slug=f"test-board-{index}",
                category=self.category, is_active=True,
            )
        first = self.client.get("/products/", {"store": "timber"})
        second = self.client.get("/products/", {"store": "timber", "page": 2})
        self.assertEqual(len(first.context["page_obj"]), 12)
        self.assertEqual(len(second.context["page_obj"]), 2)
        self.assertContains(first, "store=timber&amp;page=2")

    def test_invalid_product_price(self):
        self.board.price = Decimal("-1")
        with self.assertRaises(ValidationError) as errors:
            self.board.full_clean()
        self.assertIn("price", errors.exception.message_dict)

    def test_inactive_product_or_parent_is_hidden(self):
        self.assertEqual(self.client.get(self.draft.get_absolute_url()).status_code, 404)
        self.assertNotContains(self.client.get("/products/"), "Draft board")
        self.category.is_active = False
        self.category.save()
        self.assertEqual(self.client.get(self.board.get_absolute_url()).status_code, 404)
        self.assertNotContains(self.client.get("/"), "Oak board")
        self.pipes.store.is_active = False
        self.pipes.store.save()
        self.assertEqual(self.client.get(self.pipe.get_absolute_url()).status_code, 404)
        self.assertNotContains(self.client.get("/sitemap.xml"), "/products/pvc/")

    def test_sort_places_unknown_prices_last(self):
        Product.objects.create(name="Unpriced", slug="unpriced", category=self.category, is_active=True)
        response = self.client.get("/products/", {"sort": "price-high"})
        self.assertEqual([product.slug for product in response.context["page_obj"]], ["pvc", "oak", "unpriced"])

    def test_admin_image_upload_and_gallery(self):
        from io import BytesIO
        from tempfile import TemporaryDirectory

        from django.contrib.auth import get_user_model
        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.urls import reverse
        from PIL import Image

        admin = get_user_model().objects.create_superuser("catalogue-admin", password=None)
        self.client.force_login(admin)
        pixels = BytesIO()
        Image.new("RGB", (24, 24), "white").save(pixels, "PNG")

        with TemporaryDirectory() as media, self.settings(MEDIA_ROOT=media):
            response = self.client.post(reverse("admin:products_product_add"), {
                "category": self.category.pk, "name": "Uploaded board", "slug": "uploaded-board",
                "short_description": "Test upload", "description": "Catalogue QA only",
                "image": SimpleUploadedFile("main.png", pixels.getvalue(), "image/png"),
                "currency": "GHS", "selling_unit": "piece", "availability": "in_stock",
                "is_active": "on", "gallery-TOTAL_FORMS": 1, "gallery-INITIAL_FORMS": 0,
                "gallery-0-image": SimpleUploadedFile("detail.png", pixels.getvalue(), "image/png"),
                "gallery-0-alt_text": "Board close-up", "gallery-0-display_order": 0,
            })
            self.assertEqual(response.status_code, 302, getattr(response, "context_data", None))
            product = Product.objects.get(slug="uploaded-board")
            self.assertTrue(product.image.storage.exists(product.image.name))
            self.assertEqual(product.gallery.count(), 1)
            self.assertContains(self.client.get(product.get_absolute_url()), "Board close-up")


class ColdStoreInventoryImportTests(TestCase):
    def setUp(self):
        Store.objects.create(name="Cold Store", slug="cold-store", description="Meat products")

    def test_import_is_published_categorized_and_idempotent(self):
        call_command("import_coldstore_inventory", verbosity=0)
        first_count = Product.objects.count()
        self.assertGreater(first_count, 100)
        self.assertTrue(Product.objects.filter(name="TILAPIA", category__name="Fish and seafood").exists())
        self.assertTrue(Product.objects.filter(name="BEEF SAUSAGE (BOX)", category__name="Sausages").exists())
        self.assertTrue(Product.objects.filter(name="FULL CHICKEN (BOX)", category__name="Poultry").exists())
        self.assertFalse(Product.objects.filter(name__in=["Test 1", "TV CABLE ( 1 YARD)"]).exists())
        self.assertFalse(Product.objects.exclude(availability=Product.Availability.CONTACT).exists())
        self.assertFalse(Product.objects.exclude(price=None).exists())
        call_command("import_coldstore_inventory", verbosity=0)
        self.assertEqual(Product.objects.count(), first_count)


class ElectricalInventoryImportTests(TestCase):
    def setUp(self):
        Store.objects.create(name="Electrical Gadgets Store", slug="electrical", description="Electrical products")

    def test_import_excludes_cold_store_rows_and_is_idempotent(self):
        call_command("import_electrical_inventory", verbosity=0)
        first_count = Product.objects.count()
        self.assertEqual(first_count, 530)
        self.assertTrue(Product.objects.filter(name="100W FLOOD LIGHT", category__name="Lighting").exists())
        self.assertTrue(Product.objects.filter(name="1 POLE BREAKER", category__name="Switches, sockets and protection").exists())
        self.assertTrue(Product.objects.filter(name="0.75 FLEXIBLE CABLE RR", category__name="Cables and wiring").exists())
        self.assertFalse(Product.objects.filter(name__in=["FULL CHICKEN (ONE)", "TRIPES (KILO)"]).exists())
        self.assertFalse(Product.objects.exclude(availability=Product.Availability.CONTACT).exists())
        self.assertFalse(Product.objects.exclude(price=None).exists())
        call_command("import_electrical_inventory", verbosity=0)
        self.assertEqual(Product.objects.count(), first_count)


class PlumbingInventoryImportTests(TestCase):
    def setUp(self):
        Store.objects.create(name="Plumbing Materials Store", slug="plumbing", description="Plumbing materials")

    def test_import_excludes_test_row_and_is_idempotent(self):
        call_command("import_plumbing_inventory", verbosity=0)
        first_count = Product.objects.count()
        self.assertEqual(first_count, 258)
        self.assertTrue(Product.objects.filter(name="1 PPR PIPE", category__name="Pipes and fittings").exists())
        self.assertTrue(Product.objects.filter(name="ANGLE VALVE", category__name="Valves and water control").exists())
        self.assertTrue(Product.objects.filter(name="HUMA SHOWER", category__name="Taps and showers").exists())
        self.assertFalse(Product.objects.filter(name="Test 2").exists())
        self.assertFalse(Product.objects.exclude(availability=Product.Availability.CONTACT).exists())
        self.assertFalse(Product.objects.exclude(price=None).exists())
        call_command("import_plumbing_inventory", verbosity=0)
        self.assertEqual(Product.objects.count(), first_count)
