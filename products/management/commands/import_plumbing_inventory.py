from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.text import slugify

from products.models import Product
from stores.models import Category, Store


DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "plumbing_inventory.txt"
EXCLUDED_ROWS = {"Test 2"}


def category_for(name):
    upper = name.upper()
    if any(marker in upper for marker in ("PUMP", "WATER HEATER", "CARBON FILTER", "FILTER CANDLE")):
        return "Pumps and water systems", "pumps-and-water-systems"
    if any(marker in upper for marker in (
        "W/C", " WC", "BASIN", "SINK", "CISTERN", "SQUATT", "SEAT COVER", "CLOSE COUPLE", "WC POT",
    )):
        return "Sanitary ware and basins", "sanitary-ware-and-basins"
    if any(marker in upper for marker in ("SHOWER", " TAP", "FAUCET", "FAUCENT", "COCK", "HOSE")):
        return "Taps and showers", "taps-and-showers"
    if any(marker in upper for marker in ("VALVE", "NON RETURN", "METER", "TANK CONNECTOR", "STOP CORK", " FILTER")):
        return "Valves and water control", "valves-and-water-control"
    if any(marker in upper for marker in (
        "PIPE", "BEND", "TEE", "COUPLING", "REDUCER", "UNION", " CAP", "CLIP", "BRANCH", "ADAPTOR",
        "SOCKET", "PLUG", "TRAP", "CLEAN OUT", "BUSHING", "TUBE", "VENT",
    )):
        return "Pipes and fittings", "pipes-and-fittings"
    return "Plumbing accessories", "plumbing-accessories"


class Command(BaseCommand):
    help = "Import the verified Plumbing Store inventory without prices or stock claims."

    @transaction.atomic
    def handle(self, *args, **options):
        try:
            store = Store.objects.get(slug="plumbing", is_active=True)
        except Store.DoesNotExist as exc:
            raise CommandError("Run seed_stores before importing the Plumbing Store inventory.") from exc

        categories = {}
        created = 0
        existing = 0
        excluded = 0
        for source_index, source_name in enumerate(DATA_FILE.read_text(encoding="utf-8").splitlines(), 1):
            source_name = source_name.strip()
            if not source_name:
                continue
            if source_name in EXCLUDED_ROWS:
                excluded += 1
                continue
            category_name, category_slug = category_for(source_name)
            if category_slug not in categories:
                categories[category_slug], _ = Category.objects.get_or_create(
                    store=store,
                    slug=category_slug,
                    defaults={"name": category_name, "is_active": True},
                )
            category = categories[category_slug]
            if Product.objects.filter(category__store=store, name__iexact=source_name).exists():
                existing += 1
                continue
            Product.objects.create(
                category=category,
                name=source_name,
                slug=f"plumbing-{source_index:03}-{slugify(source_name)[:100]}",
                short_description="Plumbing Store inventory item. Contact CHARAMS to confirm current availability and price.",
                description=(
                    "This item appears on the CHARAMS Plumbing Store inventory list. "
                    "Please request a quotation or contact the company to confirm current stock, specifications and price."
                ),
                selling_unit="piece",
                availability=Product.Availability.CONTACT,
                is_active=True,
            )
            created += 1

        self.stdout.write(self.style.SUCCESS(
            f"Plumbing Store inventory ready: {created} created, {existing} already present, "
            f"{excluded} test row excluded."
        ))
