from apps.results.exceptions import StandardNotFoundError
from apps.results.models import StudentStandard


def delete_student_standard(*, standard_id: int) -> None:
    student_standard = StudentStandard.objects.filter(id=standard_id).first()
    if not student_standard:
        raise StandardNotFoundError("Standard not found")
    student_standard.delete()
