from apps.business.exceptions import BusinessReportNotFoundError, RejectionReasonRequiredError
from apps.business.models import Business, BusinessReport


def resolve_business_report(
    *, report_id: int, approve: bool, rejection_reason: str = ""
) -> BusinessReport:
    try:
        report = BusinessReport.objects.select_related("business").get(id=report_id)
    except BusinessReport.DoesNotExist:
        raise BusinessReportNotFoundError("Business report not found.")

    if approve:
        report.status = BusinessReport.ReportStatus.APPROVED
        report.save()

        # Update the business status using existing keys
        business = report.business
        business.approval_status = Business.ApprovalStatus.DECLINED
        business.status = False
        business.admin_note = "Business taken down due to approved user reports."
        business.save()
    else:
        if not rejection_reason or not rejection_reason.strip():
            raise RejectionReasonRequiredError("Rejection reason is required.")

        report.status = BusinessReport.ReportStatus.REJECTED
        report.rejection_reason = rejection_reason
        report.save()

    return report
