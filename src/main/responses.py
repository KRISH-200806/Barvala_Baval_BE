from rest_framework.response import Response
from rest_framework import status as http_status


def api_response(*, ok: bool, message: str, http_code: int = http_status.HTTP_200_OK, **extra) -> Response:
    return Response({"status": ok, "message": message, **extra}, status=http_code)
