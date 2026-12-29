from django.db import transaction

from apps.gallery.exceptions import SnehmilanYearNotFoundError
from apps.gallery.models import SnehmilanAsset, SnehmilanYear


def delete_snehmilan_year(*, year_id: int) -> None:
    year = SnehmilanYear.objects.filter(id=year_id).first()
    if not year:
        raise SnehmilanYearNotFoundError("Year not found")

    with transaction.atomic():
        SnehmilanAsset.objects.filter(year=year).delete()
        year.delete()
