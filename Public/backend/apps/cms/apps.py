from django.apps import AppConfig


class CmsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.cms"
    label = "cms"

    def ready(self) -> None:
        from apps.cms import access_role_signals, workflows

        _ = access_role_signals, workflows
