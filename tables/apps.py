from django.apps import AppConfig


class TablesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = __package__
    verbose_name = "Таблицы"
    label = "tables"
