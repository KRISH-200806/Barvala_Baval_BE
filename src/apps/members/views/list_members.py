from django.db.models import Q
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.views import APIView

from apps.members.authentication import MemberJWTAuthentication
from apps.members.models import BlockedMember, MemberEnglish, MemberGujarati
from main.pagination import DefaultPagination
from main.translations import get_translations
from main.utils import get_full_media_url, get_thumbnail_url


class ListMembersView(APIView):
    authentication_classes = [MemberJWTAuthentication]
    pagination_class = DefaultPagination

    @extend_schema(
        parameters=[
            OpenApiParameter("village_id", int, OpenApiParameter.QUERY, required=False, description="Village/Area ID"),
            OpenApiParameter("district_id", int, OpenApiParameter.QUERY, required=False, description="District ID"),
            OpenApiParameter("sub_district_id", int, OpenApiParameter.QUERY, required=False, description="Sub-District ID"),
            OpenApiParameter("search", str, OpenApiParameter.QUERY, required=False, description="Search keyword"),
            OpenApiParameter("village", str, OpenApiParameter.QUERY, required=False, description="Village name or ID"),
            OpenApiParameter("name", str, OpenApiParameter.QUERY, required=False, description="Member name"),
        ]
    )
    def get(self, request):
        translations = get_translations(request)
        language = request.GET.get("language", "en")
        village_param = request.GET.get("village_id") or request.GET.get("village")
        district_param = request.GET.get("district_id") or request.GET.get("district")
        sub_district_param = request.GET.get("sub_district_id") or request.GET.get("sub_district")
        search = request.GET.get("search")
        name = request.GET.get("name")

        model = MemberGujarati if language == "gu" else MemberEnglish
        blocked_ids = BlockedMember.objects.filter(blocker=request.user).values_list("blocked_id", flat=True)
        blocker_ids = BlockedMember.objects.filter(blocked=request.user).values_list("blocker_id", flat=True)

        if model == MemberGujarati:
            members = (
                model.objects.select_related("area", "district", "sub_district")
                .only("id", "profile_image", "name", "father_name", "surname", "area__name", "district__name", "sub_district__name")
                .filter(is_deleted=False, is_approved=True)
                .exclude(member_id__in=blocked_ids)
                .exclude(member_id__in=blocker_ids)
            )
        else:
            members = (
                model.objects.select_related("area", "district", "sub_district")
                .only("id", "profile_image", "name", "father_name", "surname", "area__name", "district__name", "sub_district__name")
                .filter(is_deleted=False, is_approved=True)
                .exclude(id__in=blocked_ids)
                .exclude(id__in=blocker_ids)
            )

        if village_param:
            if str(village_param).isdigit():
                members = members.filter(area__id=village_param)
            else:
                members = members.filter(area__name__icontains=village_param)

        if district_param:
            if str(district_param).isdigit():
                members = members.filter(district__id=district_param)
            else:
                members = members.filter(district__name__icontains=district_param)

        if sub_district_param:
            if str(sub_district_param).isdigit():
                members = members.filter(sub_district__id=sub_district_param)
            else:
                members = members.filter(sub_district__name__icontains=sub_district_param)

        if search:
            search_query = (
                Q(name__icontains=search)
                | Q(father_name__icontains=search)
                | Q(surname__icontains=search)
                | Q(mobile_number__icontains=search)
                | Q(email__icontains=search)
                | Q(area__name__icontains=search)
                | Q(district__name__icontains=search)
                | Q(sub_district__name__icontains=search)
            )
            members = members.filter(search_query)

        if name:
            members = members.filter(name__icontains=name)

        members = members.order_by("-id")

        paginator = self.pagination_class()
        paginated_members = paginator.paginate_queryset(members, request)

        data = [
            {
                "id": m.id,
                "profile_image": get_full_media_url(m.profile_image, request),
                "profile_image_thumb": get_thumbnail_url(m.profile_image, (128, 128), request),
                "name": f"{m.name} {m.father_name} {m.surname}" if m.father_name else f"{m.surname} {m.name}",
                "village": m.area.name if m.area else "",
                "sub_division": m.sub_district.name if m.sub_district else "",
                "district": m.district.name if m.district else "",
            }
            for m in (paginated_members if paginated_members is not None else [])
        ]

        return paginator.get_paginated_response(
            {
                "status": True,
                "message": translations.get("users_details_fetched", "User details fetched successfully"),
                "users_data": data,
            }
        )

