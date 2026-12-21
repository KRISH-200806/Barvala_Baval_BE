from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.views import APIView

from apps.gallery.models import SnehmilanAsset, SnehmilanYear
from main.pagination import DefaultPagination
from main.responses import api_response
from main.translations import get_translations
from main.utils import get_full_media_url


class ListSnehmilanImagesView(APIView):
    pagination_class = DefaultPagination

    @extend_schema(parameters=[OpenApiParameter("year", str, OpenApiParameter.QUERY, required=False)])
    def get(self, request):
        translations = get_translations(request)
        year = request.query_params.get("year")

        if year:
            year_obj = SnehmilanYear.objects.filter(year=year).first()
            if not year_obj:
                return api_response(
                    ok=False, message=translations.get("year_not_found", "Year not found."), http_code=400
                )
            data = [{"url": get_full_media_url(asset.url, request)} for asset in year_obj.assets.all()]
        else:
            data = [{"title": asset.year.year, "image": get_full_media_url(asset.url, request)} for asset in SnehmilanAsset.objects.all()]

        paginator = self.pagination_class()
        paginated_data = paginator.paginate_queryset(data, request)
        return paginator.get_paginated_response(
            {
                "status": True,
                "message": translations.get("image_fetched", "Image fetched successfully"),
                "data": paginated_data,
            }
        )
