from apps.results.exceptions import StandardNotFoundError
from apps.results.models import StudentStandard


def update_student_standard(*, standard_id: int, standard: str | None = None, is_active: bool | None = None) -> StudentStandard:
    student_standard = StudentStandard.objects.filter(id=standard_id).first()
    if not student_standard:
        raise StandardNotFoundError("Standard not found")

    if standard:
        student_standard.standard = standard
    if is_active is not None:
        student_standard.is_active = is_active
    student_standard.save()

    return student_standard
