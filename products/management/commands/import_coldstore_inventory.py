from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.text import slugify

from products.models import Product
from stores.models import Category, Store


INVENTORY = """
AAA 20+
AAA 25+
ABID. SALMON 25+ (BOX)
ABID. SALMON 25+ (KILO)
ABIDJAN SALMON 20+ (1/4 BOX)
ABIDJAN SALMON 20+ (BOX)
ABIDJAN SALMON 20+ (KILO)
ANGLO SINEWS
ANGLO SINEWS (KILO)
BEEF LIP
BEEF LIP (15KILO)
BEEF LIP 5 Kilos
BEEF SAUSAGE (BOX)
BEEF SAUSAGE (PACK)
BEEF SNOUT
BEEF THROAT
BEEF THROAT (BOX)
BLUE WHITING
BONITO
BRAZIL BROILER (BOX)
BRAZIL BROILER (KILO)
C. BACK BOX
C. BACK KILO
C. BACK SEARA
C. BACK SEARA (KILO)
C. WING (15kilo BOX)
C. WING (BOX)
C. WING (KILO)
CANADA DRUMSTICK
CANADA DRUMSTICK KILO
CASSAVA FISH
CATFISH
CHICKEN BREAST (BOX)
CHICKEN FEET (BOX)
COW FEET (1/2 BOX)
COW FEET (BOX)
COW FEET (PACK)
FULL CHICKEN (BOX)
FULL CHICKEN (ONE)
GIZZARD (12KG PACKS)
GIZZARD (BOX)
GIZZARD (PACK)
Gizzard 12KG (BOX)
Gizzard 15KG (BOX)
GIZZARD 20KG (BOX)
GODZE SAUSAGE
GODZE SAUSAGE (PACK)
HAKE (KILO)
HAKE 10KG (BOX)
HAKE 15KG (1/2 BOX)
HAKE 15KG (BOX)
HAKE 15KG (KILO)
HEN WINGS
HEN WINGS 20KG
HEN WINGS KILOS
HERRING LINE
HERRINGS (BOX)
HM 16+ 20KG
HM 16+ 20KG KILO
HOLLAND DRUMSTICK
HOLLAND DRUMSTICK KILO
HOLLAND DRUMSTICK (15KILO) BOX
KESKINOGLU SAUSAGE (BOX)
KESKINOGLU SAUSAGE (PACK)
LAYER (KILO)
LAYER BACK (BOX)
LAYER BACK (KILO)
LAYER BACK 1/2 BOX
LAYER BOX
LEBON SAUSAGE
LEBON SAUSAGE (PACK)
LITCHIA 20KG
LITCHIA 30KG
LITCHIA(1 LINE)
LOCAL SALMON 20+
LOCAL SALMON 20+ (20KG)
LOCAL SALMON 25+
LOCAL SALMON 25+ (20KG)
LOCAL SALMON 25+ Kilos
LOCAL SALMON 25+ Pieces
MANA SAUSAGE
MANA SAUSAGE (PACK)
MINU SAUSAGE (PACK)
MINU SAUSAGE 1/2 BOX
MINU SAUSAGE 32 (BOX)
MONTAIRE DRUMSTICK (KILO)
MONTAIRE SOFT CHICKEN (1 KILO)
MONTAIRE SOFT CHICKEN (BOX)
MONTAIRE SOFT CHICKEN 1/2 BOX
MOUNTAIRE DRUMSTICK (10KG BOX)
NAT SAUSAGE (BOX)
NAT SAUSAGE (PACK)
OPAA BIG (BOX)
OPAA BIG (KILO)
P/S 14+ (LINE)
P/S 14L (KILO)
P/S 16+ BALTLANTA
P/S 16+ BOX
P/S 16+(10KG)
P/S 16F (BOX)
P/S 16F (KILO)
P/S 16L (1/2 LINE)
P/S 16L (BOX)
P/S 16L (KILO)
P/S 16L (LINE)
P/S 20 BALTLANTA
P/S 20+ 10KG
P/S 20+ BOX
P/S 20+(KILO)
P/S 20L (LINE)
P/S 20L BOX
P/S 25+ 10KG
P/S 25+(20KG)
P/S 30+ 10KG
P/S ADWOA 16+
PORK FEET
PORK FEET (1/2 BOX)
RED FISH (BIG) - BOX
RED FISH (BIG) - KILO
RED FISH (SMALL) - 1 KILO
RED FISH 25KG - BOX
RED FISH 30KG (SMALL=LINE)
RED FISH 4P (BOX) - BOX
SADIA SAUSAGE
SADIA SAUSAGE (BOX)
SADIA SAUSAGE (PACK)
SANDERSON DRUMSTICK (BOX)
SEARA SAUSAGE (1/2 BOX)
SEARA SAUSAGE (PACK)
SEARA SAUSAGE BOX
SIMONS DRUMSTICK (BOX)
SINEWS (BOX)
SINEWS (KILO)
T.K WINGS (15KILO) - KILO
T.K WINGS (15KILO) BOX
TILAPIA
TK MID-WINGS
TK TIPS (BOX)
TK TIPS (KILO)
TK WINGS (1/2 BOX)
TK WINGS (BOX)
TK WINGS (KILO)
TK WINGS 15 KILOS
TRIPES (1/2 BOX)
TRIPES (BOX)
TRIPES (KILO)
VIVA SAUSAGE
VIVA SAUSAGE PACK
"""

FISH_MARKERS = (
    "AAA ", "SALMON", "WHITING", "BONITO", "CASSAVA FISH", "CATFISH",
    "HAKE", "HERRING", "HM ", "LITCHIA", "OPAA", "P/S ", "RED FISH", "TILAPIA",
)
BEEF_MARKERS = ("SINEWS", "BEEF ", "COW FEET", "TRIPES")


def category_for(name):
    upper = name.upper()
    if "SAUSAGE" in upper:
        return "Sausages", "sausages"
    if any(marker in upper for marker in FISH_MARKERS):
        return "Fish and seafood", "fish-and-seafood"
    if "PORK" in upper:
        return "Pork", "pork"
    if any(marker in upper for marker in BEEF_MARKERS):
        return "Beef and offal", "beef-and-offal"
    return "Poultry", "poultry"


def selling_unit_for(name):
    upper = name.upper()
    if "1/4 BOX" in upper:
        return "quarter box"
    if "1/2 BOX" in upper:
        return "half box"
    if "1/2 LINE" in upper:
        return "half line"
    if "PACK" in upper:
        return "pack"
    if "KILO" in upper or " KILOS" in upper:
        return "kg"
    if "PIECES" in upper or "(ONE)" in upper:
        return "piece"
    if "LINE" in upper:
        return "line"
    if "BOX" in upper:
        return "box"
    return "piece"


class Command(BaseCommand):
    help = "Import the verified Cold Store inventory list without prices or stock claims."

    @transaction.atomic
    def handle(self, *args, **options):
        try:
            store = Store.objects.get(slug="cold-store", is_active=True)
        except Store.DoesNotExist as exc:
            raise CommandError("Run seed_stores before importing the Cold Store inventory.") from exc

        categories = {}
        created = 0
        existing = 0
        for source_name in (line.strip() for line in INVENTORY.splitlines() if line.strip()):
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
                slug=f"cold-store-{slugify(source_name)}",
                short_description="Cold Store inventory item. Contact CHARAMS to confirm current availability and price.",
                description=(
                    "This item appears on the CHARAMS Cold Store inventory list. "
                    "Please request a quotation or contact the company to confirm current stock, pack details and price."
                ),
                selling_unit=selling_unit_for(source_name),
                availability=Product.Availability.CONTACT,
                is_active=True,
            )
            created += 1

        self.stdout.write(self.style.SUCCESS(
            f"Cold Store inventory ready: {created} created, {existing} already present."
        ))
