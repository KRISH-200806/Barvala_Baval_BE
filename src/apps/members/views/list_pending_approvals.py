from rest_framework.views import APIView

from apps.members.authentication import MemberJWTAuthentication
from apps.members.models import MemberEnglish, MemberGujarati
from apps.members.permissions import IsAdminMember
from main.pagination import DefaultPagination
from main.translations import get_request_language, get_translations


class ListPendingApprovalsView(APIView):
    authentication_classes = [MemberJWTAuthentication]
    permission_classes = [IsAdminMember]
    pagination_class = DefaultPagination

    def get(self, request):
        translations = get_translations(request)
        language = get_request_language(request)

        model = MemberGujarati if language == "gu" else MemberEnglish

        members = (
            model.objects.filter(is_approved=False, is_deleted=False)
            .select_related("area")
            .only("id", "name", "father_name", "surname", "email", "mobile_number", "is_approved", "area__name")
            .order_by("-id")
        )

        paginator = self.pagination_class()
        paginated_members = paginator.paginate_queryset(members, request) or []

        gu_by_en_id = {}
        if model == MemberEnglish and paginated_members:
            gu_by_en_id = {
                g.member_id: g
                for g in MemberGujarati.objects.select_related("area")
                .only("id", "member_id", "name", "father_name", "surname", "area__name")
                .filter(member_id__in=[m.id for m in paginated_members], is_deleted=False)
            }

        data = []
        for m in paginated_members:
            gu = m if model == MemberGujarati else gu_by_en_id.get(m.id)
            village_name = m.area.name if m.area else ""
            data.append(
                {
                    "id": m.id,
                    "name": m.name,
                    "father_name": m.father_name,
                    "surname": m.surname,
                    "guj_name": gu.name if gu else "",
                    "guj_father_name": gu.father_name if gu else "",
                    "guj_surname": gu.surname if gu else "",
                    "guj_village": gu.area.name if (gu and gu.area) else village_name,
                    "email": m.email,
                    "mobile_number": m.mobile_number,
                    "village": village_name,
                    "is_approved": m.is_approved,
                }
            )

        return paginator.get_paginated_response(
            {
                "status": True,
                "message": translations.get("users_fetched_successfully", "Users fetched successfully"),
                "pending_count": paginator.page.paginator.count if paginator.page is not None else len(data),
                "users": data,
            }
        )
