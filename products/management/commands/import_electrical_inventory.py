from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.text import slugify

from products.models import Product
from stores.models import Category, Store


DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "electrical_inventory.txt"
EXCLUDED_NON_ELECTRICAL = {
    "C. BACK KILO",
    "FULL CHICKEN (ONE)",
    "LAYER (KILO)",
    "LOCAL SALMON 25+ Kilos",
    "NAT SAUSAGE (PACK)",
    "OPAA BIG (KILO)",
    "P/S 16F (KILO)",
    "P/S 20L (LINE)",
    "SEARA BROILER (KILO)",
    "TRIPES (KILO)",
}


def category_for(name):
    upper = name.upper()
    if any(marker in upper for marker in ("BULB", "LIGHT", "COB", "CHOKE", "HOLDER", "LAMP")):
        return "Lighting", "lighting"
    if any(marker in upper for marker in (
        "SWITCH", "SOCKET", "PLUG", "BREAKER", " RCD", "RCD ", "RCCB", "CHANGE OVER", "CUT OUT",
    )):
        return "Switches, sockets and protection", "switches-sockets-and-protection"
    if any(marker in upper for marker in ("FAN", "IRON", "KETTLE", "HEATER", "FRIDGE", "CONTROL BOARD")):
        return "Fans and appliances", "fans-and-appliances"
    if any(marker in upper for marker in (
        "CABLE", "WIRE", "TAPE", "TRUNKING", "EARTH ROD", "TOWER CLIP", "KABLO",
    )):
        return "Cables and wiring", "cables-and-wiring"
    if any(marker in upper for marker in (
        "BOX", "CONDUIT", "PIPE", "BEND", "COVER", "PATTRESS", "METER BOARD", "WALL PLUG", "SCREW",
    )):
        return "Boxes, conduit and installation", "boxes-conduit-and-installation"
    return "Tools and accessories", "tools-and-accessories"


def selling_unit_for(name):
    upper = name.upper()
    if "YARD" in upper:
        return "yard"
    if "BUNDLE" in upper:
        return "bundle"
    return "piece"


class Command(BaseCommand):
    help = "Import the verified Electrical Store inventory without prices or stock claims."

    @transaction.atomic
    def handle(self, *args, **options):
        try:
            store = Store.objects.get(slug="electrical", is_active=True)
        except Store.DoesNotExist as exc:
            raise CommandError("Run seed_stores before importing the Electrical Store inventory.") from exc

        categories = {}
        created = 0
        existing = 0
        excluded = 0
        for source_index, source_name in enumerate(DATA_FILE.read_text(encoding="utf-8").splitlines(), 1):
            source_name = source_name.strip()
            if not source_name:
                continue
            if source_name in EXCLUDED_NON_ELECTRICAL:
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
                slug=f"electrical-{source_index:03}-{slugify(source_name)[:100]}",
                short_description="Electrical Store inventory item. Contact CHARAMS to confirm current availability and price.",
                description=(
                    "This item appears on the CHARAMS Electrical Store inventory list. "
                    "Please request a quotation or contact the company to confirm current stock, specifications and price."
                ),
                selling_unit=selling_unit_for(source_name),
                availability=Product.Availability.CONTACT,
                is_active=True,
            )
            created += 1

        self.stdout.write(self.style.SUCCESS(
            f"Electrical Store inventory ready: {created} created, {existing} already present, "
            f"{excluded} non-electrical rows excluded."
        ))
