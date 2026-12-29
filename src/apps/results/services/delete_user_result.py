from apps.results.exceptions import ResultNotFoundError
from apps.results.models import UserResult


def delete_user_result(*, result_id: int) -> None:
    result = UserResult.objects.filter(id=result_id).first()
    if not result:
        raise ResultNotFoundError("Result not found")
    result.delete()
