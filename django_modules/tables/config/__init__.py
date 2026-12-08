# django_modules/tables/config/__init__.py

from .table import Column, TableConfig
from .actions_row import (
    ActionRowBase,
    ActionRowBadge,
    ActionRowHtmx,
    ActionRowLink,
    ActionRowModal,
)
from .actions_table import (
    ActionTableBase,
    ActionTableModal,
    ActionTableLink,
    ActionTableExport,
    ActionTableColumns,
)

__all__ = [
    # Таблица и колонки
    "Column",
    "TableConfig",
    # Действия строки
    "ActionRowBase",
    "ActionRowBadge",
    "ActionRowHtmx",
    "ActionRowLink",
    "ActionRowModal",
    # Действия шапки
    "ActionTableBase",
    "ActionTableModal",
    "ActionTableLink",
    "ActionTableExport",
    "ActionTableColumns",
]
