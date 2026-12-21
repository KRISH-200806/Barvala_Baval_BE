from apps.results.models import StudentStandard


def create_student_standard(*, standard: str, is_active: bool = False) -> StudentStandard:
    return StudentStandard.objects.create(standard=standard, is_active=is_active)
