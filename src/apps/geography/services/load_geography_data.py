import json

from django.conf import settings

from apps.geography.models import Area, District, SubDistrict


def load_geography_data(*, fixture_path=None) -> int:
    """Seeds District/SubDistrict/Area from the bundled Gujarat geography fixture. Idempotent. Returns rows created."""
    path = fixture_path or (settings.BASE_DIR / "apps" / "geography" / "fixtures" / "gujarat_geography.json")
    with open(path, "r", encoding="utf-8") as f:
        entries = json.load(f)

    created_count = 0
    for entry in entries:
        district_name = entry["DISTRICT NAME"].strip()
        sub_district_name = entry["SUB-DISTRICT NAME"].strip()
        area_names = entry["Area Name"]

        district, was_created = District.objects.get_or_create(name=district_name)
        created_count += int(was_created)

        sub_district, was_created = SubDistrict.objects.get_or_create(name=sub_district_name, district=district)
        created_count += int(was_created)

        for area_name in area_names:
            _, was_created = Area.objects.get_or_create(name=area_name.strip(), sub_district=sub_district)
            created_count += int(was_created)

    return created_count
