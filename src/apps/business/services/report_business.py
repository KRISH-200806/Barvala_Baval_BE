from apps.business.exceptions import BusinessNotFoundError, CannotReportOwnBusinessError
from apps.business.models import Business, BusinessReport
from apps.members.models import MemberEnglish


def report_business(
    *, reporter: MemberEnglish, business_id: int, reason: str
) -> BusinessReport:
    try:
        business = Business.objects.get(id=business_id, is_deleted=False)
    except Business.DoesNotExist:
        raise BusinessNotFoundError("Business not found.")

    if business.member_id == reporter.id:
        raise CannotReportOwnBusinessError("You cannot report your own business.")


    report, created = BusinessReport.objects.get_or_create(
        business=business, reporter=reporter, defaults={"reason": reason}
    )
    if not created:
        report.reason = reason
        report.status = BusinessReport.ReportStatus.PENDING
        report.save()

    return report
