from datetime import datetime

from apps.gallery.exceptions import SnehmilanYearNotFoundError
from apps.gallery.models import SnehmilanYear
from apps.results.exceptions import InvalidResultYearError, ResultNotFoundError, StandardNotFoundError
from apps.results.models import StudentStandard, UserResult


def update_user_result(
    *, result_id: int, snehmilan_year_id: int | None = None, name: str | None = None, standard_id: int | None = None, file=None
) -> UserResult:
    result = UserResult.objects.filter(id=result_id).first()
    if not result:
        raise ResultNotFoundError("Result not found")

    if snehmilan_year_id:
        try:
            snehmilan_year = SnehmilanYear.objects.get(id=snehmilan_year_id)
        except SnehmilanYear.DoesNotExist:
            raise SnehmilanYearNotFoundError("Year not found")

        try:
            if int(snehmilan_year.year) < datetime.now().year:
                raise InvalidResultYearError("Only future years are allowed")
        except ValueError:
            pass

        result.snehmilan_year = snehmilan_year

    if file:
        result.file = file
    if name:
        result.name = name
    if standard_id:
        standard = StudentStandard.objects.filter(id=standard_id).first()
        if not standard:
            raise StandardNotFoundError("Standard not found")
        result.std = standard

    result.save()
    return result
