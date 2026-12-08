# django_modules/tables/utils/sorting.py
"""Сортировка таблиц: допустимые поля, разбор sort и сборка URL."""

from django.http import QueryDict

from ..config import TableConfig


def allowed_sorts(table: TableConfig) -> list[str]:
    """Возвращает поля, по которым разрешена сортировка (из Column.sort)."""
    return [col.sort for col in table.columns if col.sort]


def resolve_sort(table: TableConfig, raw, default: str = "") -> str:
    """
    Проверяет параметр sort по белому списку колонок.

    Принимает ``field`` и ``-field``. Всё остальное (пустое, чужое поле,
    опечатка) возвращает default — без падения order_by.
    """
    if raw:
        field = raw[1:] if raw.startswith("-") else raw
        if field in allowed_sorts(table):
            return raw
    return default


def toggle_sort(current: str, field: str) -> str:
    """Переключает направление сортировки: name -> -name, -name -> name."""
    return f"-{field}" if current == field else field


def build_sort_url(request, *, page_url: str = "", current_sort: str = "", column_sort: str = "") -> str:
    """
    Строит URL сортировки с сохранением текущих GET-параметров.

    page удаляется (сортировка возвращает на первую страницу),
    sort переключается. Остальные параметры (фильтры, q, per_page) сохраняются.
    """
    if not column_sort:
        return ""

    base, _, query = (page_url or "").partition("?")
    if not base and request:
        base = request.path

    params = QueryDict(query, mutable=True)
    if request is not None:
        for key, values in request.GET.lists():
            params.setlist(key, values)

    params.pop("page", None)
    params["sort"] = toggle_sort(current_sort, column_sort)

    return f"{base}?{params.urlencode()}" if params else base
