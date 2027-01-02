from rest_framework.views import APIView

from apps.members.authentication import MemberJWTAuthentication
from apps.members.models import MemberEnglish, MemberGujarati
from apps.members.permissions import IsAdminMember
from main.pagination import DefaultPagination
from main.translations import get_translations


class ListPendingApprovalsView(APIView):
    authentication_classes = [MemberJWTAuthentication]
    permission_classes = [IsAdminMember]
    pagination_class = DefaultPagination

    def get(self, request):
        translations = get_translations(request)
        language = request.GET.get("language", "en")

        model = MemberGujarati if language == "gu" else MemberEnglish

        members = (
            model.objects.filter(is_approved=False, is_deleted=False)
            .select_related("area")
            .only("id", "name", "father_name", "surname", "email", "mobile_number", "is_approved", "area__name")
            .order_by("-id")
        )

        paginator = self.pagination_class()
        paginated_members = paginator.paginate_queryset(members, request)

        data = [
            {
                "id": m.id,
                "name": m.name,
                "father_name": m.father_name,
                "surname": m.surname,
                "email": m.email,
                "mobile_number": m.mobile_number,
                "village": m.area.name if m.area else "",
                "is_approved": m.is_approved,
            }
            for m in (paginated_members if paginated_members is not None else [])
        ]

        return paginator.get_paginated_response(
            {
                "status": True,
                "message": translations.get("users_fetched_successfully", "Users fetched successfully"),
                "pending_count": paginator.page.paginator.count if paginator.page is not None else len(data),
                "users": data,
            }
        )
