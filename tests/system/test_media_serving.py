from django.test import override_settings
from rest_framework import status
from rest_framework.test import APIClient


def test_media_and_api_media_served_when_debug_false_with_cors(tmp_path):
    media_file = tmp_path / "announcements" / "sample.jpg"
    media_file.parent.mkdir(parents=True, exist_ok=True)
    media_file.write_bytes(b"\xff\xd8\xff\xe0test-jpeg")

    client = APIClient()
    with override_settings(DEBUG=False, MEDIA_ROOT=tmp_path):
        for prefix in ("/media/", "/api/media/"):
            response = client.get(
                f"{prefix}announcements/sample.jpg",
                HTTP_ORIGIN="http://localhost:54321",
            )
            assert response.status_code == status.HTTP_200_OK
            assert b"".join(response.streaming_content) == b"\xff\xd8\xff\xe0test-jpeg"
            assert response["Access-Control-Allow-Origin"] == "*"
