from drf_spectacular.extensions import OpenApiAuthenticationExtension


class MemberJWTAuthenticationScheme(OpenApiAuthenticationExtension):
    target_class = "apps.members.authentication.MemberJWTAuthentication"
    name = "memberJWTAuth"

    def get_security_definition(self, auto_schema):
        return {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "Token from POST /api/members/login/ or /api/members/verify-otp/",
        }
