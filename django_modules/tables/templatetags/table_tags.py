# django_modules/tables/templatetags/table_tags.py
"""Шаблонные теги и фильтры расширения tables."""

import builtins

from django import template

from ..utils.sorting import build_sort_url

try:  # django-rules — необязательная зависимость.
    import rules as rules_lib
except ImportError:  # pragma: no cover - зависит от окружения проекта
    rules_lib = None

register = template.Library()


@register.filter
def getattr(obj, attr):
    """Получает атрибут объекта по имени. Поддерживает вложенность через точку."""
    if not obj:
        return ""
    parts = attr.split(".")
    value = obj
    for part in parts:
        value = builtins.getattr(value, part, "")
        if not value and value != 0 and value is not False:
            break
    return value


@register.filter
def display(value, fallback="-"):
    """
    Отображаемое значение ячейки.

    None и пустая строка → fallback. Значимые falsy-значения (0, False)
    не подменяются: 0 выводится как 0, False — как «Нет», True — как «Да».
    """
    if value is None or value == "":
        return fallback
    if value is True:
        return "Да"
    if value is False:
        return "Нет"
    return value


@register.simple_tag
def plural_ru(count, one, few, many):
    """Русская форма числа с существительным: 1 запись, 2 записи, 5 записей."""
    try:
        number = abs(int(count))
    except (TypeError, ValueError):
        number = 0

    if number % 10 == 1 and number % 100 != 11:
        form = one
    elif 2 <= number % 10 <= 4 and not 12 <= number % 100 <= 14:
        form = few
    else:
        form = many
    return f"{number} {form}"


@register.simple_tag(takes_context=True)
def sort_url(context, column_sort):
    """
    Строит URL сортировки с сохранением текущих GET-параметров.

    Источник page_url: TableConfig.page_url → page_url из контекста → request.path.
    Параметр page удаляется (сортировка возвращает на первую страницу),
    sort переключается: name -> -name, -name -> name.
    """
    if not column_sort:
        return ""

    request = context.get("request")
    table = context.get("table")
    if not isinstance(table, dict):
        table = {}
    page_url = (
        table.get("page_url")
        or context.get("page_url")
        or (request.path if request else "")
    )
    current_sort = table.get("sort") or context.get("sort") or ""

    return build_sort_url(
        request,
        page_url=page_url,
        current_sort=current_sort,
        column_sort=column_sort,
    )


@register.simple_tag(takes_context=True)
def check_perm(context, permission, obj=None):
    """
    Проверяет право пользователя.

    Если ``permission`` пусто — доступ разрешён. Если установлен
    ``django-rules``, проверка идёт через него (включая объектные права);
    иначе используется стандартный ``user.has_perm(permission, obj)``.

    Args:
        permission: имя права ("app.action_model") или None.
        obj: объект для объектной проверки (опционально).

    Returns:
        bool
    """
    if not permission:
        return True

    request = context.get("request")
    user = builtins.getattr(request, "user", None)
    if not request or not user or not user.is_authenticated:
        return False

    if rules_lib is not None:
        try:
            return bool(rules_lib.has_perm(permission, user, obj))
        except Exception:  # noqa: BLE001 - rules не должен ломать рендер
            pass
    return bool(user.has_perm(permission, obj))
