from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from enquiries.models import QuotationThrottle


class Command(BaseCommand):
    help = "Remove quotation rate-limit buckets older than one day."

    def handle(self, *args, **options):
        count, _ = QuotationThrottle.objects.filter(window__lt=timezone.now() - timedelta(days=1)).delete()
        self.stdout.write(f"Removed {count} expired rate-limit buckets.")
