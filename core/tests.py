import json
import re
from io import BytesIO
from pathlib import Path

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.contrib.auth import get_user_model
from django.conf import settings
from django.test import TestCase
from django.urls import reverse
from PIL import Image

from core.context import whatsapp_link
from core.models import CompanyInformation, validate_image
from stores.models import Store


class SiteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_stores", verbosity=0)

    def test_public_pages(self):
        for url in ("/", "/about/", "/contact/", "/stores/", "/products/", "/quote/", "/robots.txt", "/sitemap.xml"):
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_homepage_has_organization_and_website_structured_data(self):
        response = self.client.get("/")
        payloads = [
            json.loads(value)
            for value in re.findall(
                rb'<script type="application/ld\+json">(.*?)</script>', response.content
            )
        ]
        self.assertEqual([payload["@type"] for payload in payloads], ["Organization", "WebSite"])
        self.assertEqual(payloads[0]["address"]["addressLocality"], "Sunyani")
        self.assertIn("google.com/maps/dir/", payloads[0]["hasMap"])

    def test_homepage_has_no_visible_slideshow_controls(self):
        response = self.client.get("/")
        self.assertNotContains(response, 'class="slide-control"')
        self.assertNotContains(response, 'class="slide-next"')
        self.assertContains(response, "data-slide-name")

    def test_all_store_cards_use_the_requested_priority_order(self):
        expected = ["cold-store", "electrical", "plumbing", "timber"]
        self.assertEqual(list(Store.objects.values_list("slug", flat=True)), expected)
        for url in ("/", "/stores/"):
            with self.subTest(url=url):
                content = self.client.get(url).content.decode()
                positions = [content.index(f'data-store="{slug}"') for slug in expected]
                self.assertEqual(positions, sorted(positions))

    def test_mobile_slideshow_uses_zoom_transitions_with_reduced_motion(self):
        script = Path(settings.BASE_DIR, "static", "js", "site.js").read_text(encoding="utf-8")
        stylesheet = Path(settings.BASE_DIR, "static", "css", "site.css").read_text(encoding="utf-8")
        self.assertIn("window.setInterval(advance, slideInterval)", script)
        self.assertNotIn("if (!reducedMotion.matches)", script)
        self.assertIn("outgoing.classList.add('leaving')", script)
        self.assertIn("@keyframes hero-zoom-in", stylesheet)
        self.assertIn("@keyframes hero-zoom-out", stylesheet)
        self.assertIn("hero-zoom-in-reduced", stylesheet)

    def test_store_cards_do_not_show_illustrative_image_badges(self):
        self.assertNotContains(self.client.get("/stores/"), "Illustrative image")
        self.assertNotContains(self.client.get("/"), "Illustrative image")

    def test_contact_page_links_to_google_maps_directions(self):
        response = self.client.get("/contact/")
        self.assertContains(response, "Get Google Maps directions")
        self.assertContains(response, "destination_place_id=ChIJbX5pUnXP2g8RK1e-ZpbotAY")

    def test_directions_control_is_visible_on_every_public_html_page(self):
        urls = ["/", "/about/", "/stores/", "/stores/timber/", "/products/", "/contact/", "/quote/"]
        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertContains(response, 'class="directions-fab"')
                self.assertContains(response, "Get directions")
                self.assertContains(response, "Google Maps (opens in a new tab)")

    def test_all_stores_and_cold_store_copy(self):
        for store in Store.objects.all():
            with self.subTest(store=store.slug):
                self.assertContains(self.client.get(store.get_absolute_url()), store.name)
        self.assertContains(self.client.get("/stores/cold-store/"), "meat products")

    def test_seed_is_idempotent(self):
        Store.objects.filter(slug="timber").update(description="Updated company copy")
        call_command("seed_stores", verbosity=0)
        self.assertEqual(Store.objects.count(), 4)
        self.assertEqual(CompanyInformation.objects.count(), 1)
        self.assertEqual(Store.objects.get(slug="timber").description, "Updated company copy")

    def test_whatsapp_message_encoding(self):
        self.assertEqual(whatsapp_link("", "hello"), "")
        self.assertEqual(
            whatsapp_link("233200000000", "PVC & pipe?"),
            "https://wa.me/233200000000?text=PVC+%26+pipe%3F",
        )

    def test_image_validation(self):
        data = BytesIO()
        Image.new("RGB", (20, 20)).save(data, "PNG")
        validate_image(SimpleUploadedFile("sample.png", data.getvalue()))
        for upload in (
            SimpleUploadedFile("fake.png", b"invalid"),
            SimpleUploadedFile("renamed.jpg", data.getvalue()),
            SimpleUploadedFile("too-large.png", b"x" * (5 * 1024 * 1024 + 1)),
        ):
            with self.subTest(name=upload.name), self.assertRaises(ValidationError):
                validate_image(upload)

    def test_admin_can_update_public_contact_details(self):
        administrator = get_user_model().objects.create_superuser("company-admin", password="test-password")
        self.client.force_login(administrator)
        company = CompanyInformation.objects.get()
        response = self.client.post(
            reverse("admin:core_companyinformation_change", args=[company.pk]),
            {
                "name": company.name,
                "address": company.address,
                "phone": "+233 35 200 0000",
                "whatsapp": "233200000000",
                "email": "contact@example.com",
                "about": company.about,
                "selling_points": company.selling_points,
                "facebook": "",
                "instagram": "",
                "maps_link": company.maps_link,
                "_save": "Save",
            },
        )
        self.assertEqual(response.status_code, 302)
        company.refresh_from_db()
        self.assertEqual(company.phone, "+233 35 200 0000")
        self.assertEqual(company.whatsapp, "233200000000")
        self.assertEqual(company.email, "contact@example.com")
        contact = self.client.get("/contact/")
        self.assertContains(contact, "tel:+233 35 200 0000")
        self.assertContains(contact, "mailto:contact@example.com")
        self.assertContains(contact, "https://wa.me/233200000000")
