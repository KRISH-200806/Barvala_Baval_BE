from rest_framework.views import APIView

from apps.events.models import Announcements
from main.pagination import DefaultPagination
from main.translations import get_translations
from main.utils import get_full_media_url


class ListAnnouncementsView(APIView):
    pagination_class = DefaultPagination

    def get(self, request):
        translations = get_translations(request)

        announcements = Announcements.objects.filter(is_deleted=False).order_by("-id")

        paginator = self.pagination_class()
        paginated_qs = paginator.paginate_queryset(announcements, request)

        paginated_data = [
            {
                "id": a.id,
                "image": get_full_media_url(a.image, request),
                "title": a.title,
                "show_result_button": a.show_result_button,
                "date": a.date.strftime("%d-%m-%Y") if a.date else None,
            }
            for a in (paginated_qs if paginated_qs is not None else [])
        ]

        response = paginator.get_paginated_response(
            {
                "status": True,
                "message": translations.get("announcements_fetched_successfully", "Announcements fetched successfully"),
                "announcements": paginated_data,
            }
        )
        response["Cache-Control"] = "public, max-age=60"
        return response
