from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework.exceptions import AuthenticationFailed, ValidationError as DRFValidationError
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    if isinstance(exc, DjangoValidationError):
        detail = exc.message_dict if hasattr(exc, "message_dict") else exc.messages
        exc = DRFValidationError(detail)

    response = exception_handler(exc, context)

    if response is not None:
        if isinstance(exc, AuthenticationFailed) and isinstance(exc.detail, dict) and "code" in exc.detail:
            response.data = {
                "status": False,
                "code": str(exc.detail["code"]),
                "message": str(exc.detail.get("message", "Authentication failed")),
            }
            return response
        response.data = {
            "error": {
                "status_code": response.status_code,
                "detail": response.data,
            }
        }

    return response
