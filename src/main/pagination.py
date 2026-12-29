from django.core.paginator import InvalidPage
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response


class DefaultPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 50

    def paginate_queryset(self, queryset, request, view=None):
        page_size = self.get_page_size(request)
        if not page_size:
            return None

        paginator = self.django_paginator_class(queryset, page_size)
        page_number = self.get_page_number(request, view)

        try:
            self.page = paginator.page(page_number)
        except InvalidPage:
            self.page = None
            self.request = request
            self.invalid_page_count = paginator.count
            return []

        if paginator.num_pages > 1 and self.template:
            self.display_page_controls = True

        self.request = request
        return list(self.page)

    def get_paginated_response(self, data):
        if self.page is None:
            return Response(
                {
                    "count": getattr(self, "invalid_page_count", 0),
                    "next": None,
                    "previous": None,
                    "results": data,
                }
            )
        return Response(
            {
                "count": self.page.paginator.count,
                "next": self.get_next_link(),
                "previous": self.get_previous_link(),
                "results": data,
            }
        )

    def get_next_link(self):
        if self.page is None:
            return None
        return super().get_next_link()

    def get_previous_link(self):
        if self.page is None:
            return None
        return super().get_previous_link()

