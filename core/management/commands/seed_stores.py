from django.core.management.base import BaseCommand
from django.db import transaction

from core.models import CompanyInformation
from stores.models import Store

MAPS_DIRECTIONS_URL = (
    "https://www.google.com/maps/dir/?api=1&"
    "destination=CHARAMS+COMPANY+LIMITED%2C+Area+2+Opposite+Old+Slaughterhouse%2C+Sunyani%2C+Ghana&"
    "destination_place_id=ChIJbX5pUnXP2g8RK1e-ZpbotAY"
)

STORES = [
    ("cold-store", "Cold Store", "Browse meat products and check available pack sizes and selling units."),
    ("electrical", "Electrical Gadgets Store", "Explore electrical products and accessories."),
    ("plumbing", "Plumbing Materials Store", "Explore materials for plumbing installations and repairs."),
    ("timber", "Timber Store", "Browse timber for building, carpentry and joinery."),
]


class Command(BaseCommand):
    help = "Initialize the company profile and four stores without overwriting edits."

    @transaction.atomic
    def handle(self, *args, **options):
        CompanyInformation.objects.get_or_create(pk=1, defaults={"maps_link": MAPS_DIRECTIONS_URL})
        for order, (slug, name, description) in enumerate(STORES, 1):
            Store.objects.get_or_create(slug=slug, defaults={
                "name": name, "description": description, "display_order": order,
            })
        self.stdout.write(self.style.SUCCESS("Company profile and stores are ready."))
