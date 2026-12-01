from django.apps import AppConfig


class McpGatewayConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.mcpgateway"
    label = "mcpgateway"

    def ready(self) -> None:
        from apps.mcpgateway import signals

        signals.connect()
