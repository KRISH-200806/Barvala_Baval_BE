from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient


def test_cors_preflight_allows_flutter_web_headers():
    client = APIClient()
    origin = "http://localhost:54321"
    response = client.options(
        reverse("members:register"),
        HTTP_ORIGIN=origin,
        HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
        HTTP_ACCESS_CONTROL_REQUEST_HEADERS="content-type,accept-language,versioncode,devicetype",
    )

    assert response.status_code == status.HTTP_200_OK
    assert response["Access-Control-Allow-Origin"] == "*"
    allowed_headers = response["Access-Control-Allow-Headers"].lower()
    for header in ("accept-language", "versioncode", "devicetype", "content-type"):
        assert header in allowed_headers

