from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import Client, TestCase
from django.urls import reverse

from enquiries.models import QuotationRequest
from products.models import Product
from stores.models import Category, Store


class QuotationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        store = Store.objects.create(name="Cold Store", slug="cold-store")
        category = Category.objects.create(store=store, name="Test meats", slug="test-meats")
        cls.first = Product.objects.create(
            category=category, name="Test product A", slug="test-a", is_active=True, selling_unit="kg",
        )
        cls.second = Product.objects.create(category=category, name="Test product B", slug="test-b", is_active=True)
        cls.staff = get_user_model().objects.create_user("staff", is_staff=True)
        cls.clerk = get_user_model().objects.create_user("clerk", is_staff=True)
        cls.clerk.user_permissions.set(Permission.objects.filter(
            content_type__app_label="enquiries",
            codename__in=["view_quotationrequest", "change_quotationrequest"],
        ))

    def payload(self, **overrides):
        return {
            "customer_name": "Test Customer", "phone": "+233200000000",
            "preferred_contact_method": "phone", "form-TOTAL_FORMS": "2",
            "form-INITIAL_FORMS": "0", "form-0-product": str(self.first.pk),
            "form-0-quantity": "2.5", "form-1-product": str(self.second.pk), "form-1-quantity": "1",
            **overrides,
        }

    def test_prefill_and_multi_product_submission(self):
        response = self.client.get("/quote/", {"product": self.first.slug})
        self.assertContains(response, f'value="{self.first.pk}" selected')
        response = self.client.post("/quote/", self.payload(), follow=True)
        quote = QuotationRequest.objects.get()
        self.assertContains(response, quote.reference_number)
        self.assertNotContains(response, quote.phone)
        self.assertEqual(quote.items.count(), 2)
        self.assertEqual(str(quote.items.first().quantity), "2.50")
        self.assertRedirects(Client().get("/quote/received/"), "/quote/")

    def test_rejects_invalid_form_and_duplicate_products(self):
        invalid_payloads = [
            {"preferred_contact_method": "email"}, {"form-0-quantity": "-1"},
            {"form-1-product": str(self.first.pk)}, {"website": "spam"},
            {"form-TOTAL_FORMS": "30"},
        ]
        for invalid in invalid_payloads:
            with self.subTest(invalid=invalid):
                self.assertEqual(self.client.post("/quote/", self.payload(**invalid)).status_code, 200)
                self.assertFalse(QuotationRequest.objects.exists())

    def test_blank_optional_rows_and_deleted_duplicates(self):
        data = self.payload(**{
            "form-TOTAL_FORMS": "4", "form-2-product": str(self.first.pk),
            "form-2-quantity": "1", "form-2-DELETE": "on",
        })
        self.assertRedirects(self.client.post("/quote/", data), "/quote/received/")
        self.assertEqual(QuotationRequest.objects.get().items.count(), 2)

    def test_inactive_products_cannot_be_requested(self):
        Product.objects.filter(pk=self.first.pk).update(is_active=False)
        response = self.client.post("/quote/", self.payload())
        self.assertContains(response, "Select a valid choice")
        self.assertFalse(QuotationRequest.objects.exists())

    def test_unique_references_and_preserved_snapshots(self):
        self.client.post("/quote/", self.payload())
        self.client.post("/quote/", self.payload())
        self.assertEqual(QuotationRequest.objects.values("reference_number").distinct().count(), 2)
        self.first.delete()
        line = QuotationRequest.objects.first().items.first()
        self.assertEqual(line.product_name, "Test product A")
        self.assertEqual(line.selling_unit, "kg")
        self.assertIsNone(line.product_id)

    def test_admin_status_update_and_unauthorized_access(self):
        self.client.post("/quote/", self.payload())
        quote = QuotationRequest.objects.get()
        url = reverse("admin:enquiries_quotationrequest_change", args=[quote.pk])
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(url).status_code, 403)
        self.client.force_login(self.clerk)
        self.assertContains(self.client.get(url), "Test product A")
        response = self.client.post(url, {
            "status": "reviewed", "internal_notes": "Checked stock.",
            "items-TOTAL_FORMS": "2", "items-INITIAL_FORMS": "2", "_save": "Save",
        })
        self.assertEqual(response.status_code, 302)
        quote.refresh_from_db()
        self.assertEqual(quote.status, "reviewed")

    def test_csrf_and_rate_limit(self):
        self.assertEqual(Client(enforce_csrf_checks=True).post("/quote/", self.payload()).status_code, 403)
        for _ in range(10):
            self.assertEqual(self.client.post("/quote/", self.payload(website="spam")).status_code, 200)
        self.assertEqual(self.client.post("/quote/", self.payload()).status_code, 429)
        self.assertFalse(QuotationRequest.objects.exists())
