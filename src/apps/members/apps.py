from django.apps import AppConfig


class MembersConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.members"
    label = "members"

    def ready(self):
        import apps.members.schema  # noqa: F401 — registers the drf-spectacular auth scheme
