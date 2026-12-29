from django.core.management.base import BaseCommand

from apps.geography.services.load_geography_data import load_geography_data


class Command(BaseCommand):
    help = "Seeds District/SubDistrict/Area from the bundled Gujarat geography fixture."

    def handle(self, *args, **options):
        created_count = load_geography_data()
        self.stdout.write(self.style.SUCCESS(f"Created {created_count} geography rows"))
