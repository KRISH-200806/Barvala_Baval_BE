from datetime import datetime

from apps.gallery.exceptions import SnehmilanYearNotFoundError
from apps.gallery.models import SnehmilanYear
from apps.results.exceptions import InvalidResultYearError, StandardNotFoundError
from apps.results.models import StudentStandard, UserResult


def create_user_result(*, member, snehmilan_year_id: int, name: str, standard_id: int | None, file) -> UserResult:
    try:
        snehmilan_year = SnehmilanYear.objects.get(id=snehmilan_year_id)
    except SnehmilanYear.DoesNotExist:
        raise SnehmilanYearNotFoundError("Year not found")

    try:
        if int(snehmilan_year.year) < datetime.now().year:
            raise InvalidResultYearError("Only future years are allowed")
    except ValueError:
        pass

    standard = None
    if standard_id:
        standard = StudentStandard.objects.filter(id=standard_id).first()
        if not standard:
            raise StandardNotFoundError("Standard not found")

    return UserResult.objects.create(user=member, snehmilan_year=snehmilan_year, file=file, name=name, std=standard)
