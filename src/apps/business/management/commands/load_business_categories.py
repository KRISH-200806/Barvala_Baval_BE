from django.core.management.base import BaseCommand

from apps.business.services.load_business_categories import load_business_categories


class Command(BaseCommand):
    help = "Seeds MainCategory/SubCategory from the bundled business-categories fixture."

    def handle(self, *args, **options):
        created_count = load_business_categories()
        self.stdout.write(self.style.SUCCESS(f"Created {created_count} business category rows"))
