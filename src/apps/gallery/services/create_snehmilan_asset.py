from apps.gallery.models import SnehmilanAsset, SnehmilanYear


def create_snehmilan_asset(*, year: str, url: str) -> SnehmilanAsset | None:
    """Manual replacement for the reference project's Selenium scraper — adds one
    asset URL for a year, idempotently. Returns None if the URL is already stored."""
    year_obj, _ = SnehmilanYear.objects.get_or_create(year=year)

    if SnehmilanAsset.objects.filter(year=year_obj, url=url).exists():
        return None

    return SnehmilanAsset.objects.create(year=year_obj, url=url)
