from rest_framework.views import APIView

from apps.business.models import Business
from apps.members.authentication import MemberJWTAuthentication
from apps.members.permissions import IsAdminMember
from main.pagination import DefaultPagination
from main.translations import get_request_language, get_translations
from main.utils import get_full_media_url


class ListPendingBusinessesView(APIView):
    authentication_classes = [MemberJWTAuthentication]
    permission_classes = [IsAdminMember]
    pagination_class = DefaultPagination

    def get(self, request):
        translations = get_translations(request)
        language = get_request_language(request)

        businesses = (
            Business.objects.filter(approval_status=Business.ApprovalStatus.PENDING, is_deleted=False)
            .select_related(
                "member",
                "member_guj",
                "member__area",
                "member__sub_district",
                "member__district",
                "business_type",
                "business_sub_category",
            )
            .order_by("-id")
        )

        paginator = self.pagination_class()
        paginated_businesses = paginator.paginate_queryset(businesses, request)

        data = []
        for b in (paginated_businesses if paginated_businesses is not None else []):
            if language == "gu":
                name = b.member_guj.name if b.member_guj else ""
                father_name = b.member_guj.father_name if b.member_guj else ""
            else:
                name = b.member.name if b.member else ""
                father_name = b.member.father_name if b.member else ""

            data.append(
                {
                    "business_id": b.id,
                    "business_name": b.business_name,
                    "business_address": b.business_address,
                    "phone_number": b.phone_number,
                    "whatsapp_number": b.whatsapp_number,
                    "category": b.business_type.name if b.business_type else "",
                    "sub_category": b.business_sub_category.name if b.business_sub_category else "",
                    "banner": get_full_media_url(b.business_banner, request),
                    "approval_status": b.approval_status,
                    "admin_note": b.admin_note,
                    "profile": get_full_media_url(b.member.profile_image if b.member else None, request),
                    "name": name,
                    "father_name": father_name,
                    "village": b.member.area.name if b.member and b.member.area else "",
                    "sub_district": b.member.sub_district.name if b.member and b.member.sub_district else "",
                    "district": b.member.district.name if b.member and b.member.district else "",
                }
            )

        return paginator.get_paginated_response(
            {
                "status": True,
                "message": translations.get(
                    "business_advertisement_fetched_successfully", "Business Advertisement fetched successfully"
                ),
                "pending_businesses": data,
            }
        )
