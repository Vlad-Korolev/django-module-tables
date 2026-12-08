# django_module/tables/__init__.py
"""Таблицы: конфигурация, действия, сортировка и шаблонные теги.

Публичный API::

    from django_module.tables import Column, TableConfig, ActionRowLink

Шаблон: ``tables/components/table.html``.
Скрипты: ``tables/js/{table_columns,table_copy,table_csv}.js``.
"""
__version__ = "2.0.0"


from .config import (
    ActionRowBadge,
    ActionRowBase,
    ActionRowHtmx,
    ActionRowLink,
    ActionRowModal,
    ActionTableBase,
    ActionTableColumns,
    ActionTableExport,
    ActionTableLink,
    ActionTableModal,
    Column,
    TableConfig,
)
from .utils import allowed_sorts, build_sort_url, resolve_sort, toggle_sort

__all__ = [
    "ActionRowBadge",
    "ActionRowBase",
    "ActionRowHtmx",
    "ActionRowLink",
    "ActionRowModal",
    "ActionTableBase",
    "ActionTableColumns",
    "ActionTableExport",
    "ActionTableLink",
    "ActionTableModal",
    "Column",
    "TableConfig",
    "allowed_sorts",
    "build_sort_url",
    "resolve_sort",
    "toggle_sort",
]
