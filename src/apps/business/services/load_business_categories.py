import json

from django.conf import settings

from apps.business.models import MainCategory, SubCategory


def load_business_categories(*, fixture_path=None) -> int:
    """Seeds MainCategory/SubCategory from the bundled taxonomy fixture. Idempotent. Returns rows created."""
    path = fixture_path or (settings.BASE_DIR / "apps" / "business" / "fixtures" / "business_categories.json")
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    created_count = 0
    for category in data.get("indianBusinessCategories", []):
        main_category_name = category.get("categoryName", "").strip()
        if not main_category_name:
            continue

        main_category, was_created = MainCategory.objects.get_or_create(name=main_category_name)
        created_count += int(was_created)

        for subcategory_name in category.get("subcategories", []):
            sub_name = subcategory_name.strip()
            if not sub_name:
                continue
            _, was_created = SubCategory.objects.get_or_create(name=sub_name, main_category=main_category)
            created_count += int(was_created)

    return created_count
