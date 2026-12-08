# django_modules/tables/config/table.py

"""Конфигураторы таблицы и колонок: Column, TableConfig."""

import re
from dataclasses import dataclass, field
from typing import Any, Optional

# Допустимые типы ячеек и выравнивание колонок.
COLUMN_TYPES = frozenset(
    {"text", "badge", "status", "date", "active", "actions", "icon_text", "icon"}
)
COLUMN_ALIGNS = frozenset({"start", "center", "end"})

# table_id используется в HTML-id, data-атрибутах и localStorage.
TABLE_ID_RE = re.compile(r"^[A-Za-z0-9_-]+$")


def _slug(value: str) -> str:
    """Приводит строку к безопасному идентификатору таблицы."""
    return re.sub(r"[^0-9A-Za-z_-]+", "_", value).strip("_")


@dataclass
class Column:
    """Конфигурация колонки таблицы."""

    id: str
    label: str
    type: str = "text"
    sort: Optional[str] = None
    icon: Optional[str] = None
    td_class: str = ""
    th_class: str = ""
    align: str = "start"
    copy: bool = False
    copy_data: str = ""
    badge_class_field: str = ""
    icon_field: str = ""
    icon_class_field: str = ""
    title_field: str = ""
    link_field: str = ""
    """Поле/свойство объекта с URL, в который оборачивается ячейка (``icon_text``)."""

    def __post_init__(self) -> None:
        """Проверяет конфигурацию колонки на этапе создания, а не в шаблоне."""
        if self.type not in COLUMN_TYPES:
            raise ValueError(f"Column '{self.id}': неизвестный type '{self.type}'. Допустимо: {sorted(COLUMN_TYPES)}")
        if self.align not in COLUMN_ALIGNS:
            raise ValueError(f"Column '{self.id}': неизвестный align '{self.align}'. Допустимо: {sorted(COLUMN_ALIGNS)}")

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "label": self.label,
            "type": self.type,
            "sort": self.sort,
            "icon": self.icon,
            "td_class": self.td_class,
            "th_class": self.th_class,
            "align": self.align,
            "copy": self.copy,
            "copy_data": self.copy_data,
            "badge_class_field": self.badge_class_field,
            "icon_field": self.icon_field,
            "icon_class_field": self.icon_class_field,
            "title_field": self.title_field,
            "link_field": self.link_field,
        }


@dataclass
class TableConfig:
    """Конфигурация таблицы."""

    # region Обязательные
    title: str
    table_id: str = ""
    icon: str = "bi-table"
    columns: list = field(default_factory=list)
    # endregion

    # region Права
    permission: Optional[str] = None
    """Право на просмотр таблицы. Если задано — проверяется через rules."""
    permission_message: str = "Недостаточно прав для просмотра"
    permission_hint: str = ""
    # endregion

    # region Действия шапки
    actions_table: list = field(default_factory=list)
    # endregion

    # region Действия со строками
    actions_row: list = field(default_factory=list)
    # endregion

    # region HTMX
    target: str = "#list-table-container"
    include: str = ""
    page_url: str = ""
    """URL страницы для сортировки. Пусто — берётся из контекста шаблона."""
    sort: str = ""
    """Текущая сортировка. Пусто — берётся из контекста шаблона."""
    sortable: bool = True
    # endregion

    # region Пустое состояние
    empty_message: str = "Ничего не найдено"
    empty_hint: str = ""
    empty_link: str = ""
    empty_icon: str = "bi-inbox"
    # endregion

    # region Кликабельные строки
    row_clickable: bool = False
    row_click_url: Optional[str] = None
    row_click_url_param: str = "uuid"
    row_click_target: str = "#modal-content"
    row_click_modal: str = "#modal"
    # endregion

    # region Данные
    items: Any = None
    paginator: Any = None
    is_paginated: bool = False
    # endregion

    # region Дополнительно
    extra_html: str = ""
    # endregion

    def __post_init__(self) -> None:
        """
        Выводит table_id из target, если он не задан явно.

        table_id нужен для data-table-id (экспорт) и селектора колонок.
        Если на одной странице несколько таблиц с одинаковым target —
        задавайте table_id явно, иначе настройки колонок будут общими.
        """
        if self.row_clickable and not self.row_click_url:
            raise ValueError(f"TableConfig '{self.title}': row_clickable=True требует row_click_url.")

        if self.table_id:
            if not TABLE_ID_RE.match(self.table_id):
                raise ValueError(
                    f"TableConfig '{self.title}': table_id '{self.table_id}' содержит недопустимые символы. "
                    "Разрешены буквы, цифры, '_' и '-'."
                )
            return

        base = _slug((self.target or "table").lstrip("#")) or "table"
        self.table_id = base

    def as_dict(self) -> dict:
        result = {}
        for field_name in self.__dataclass_fields__:
            value = getattr(self, field_name)
            if field_name == "columns":
                result[field_name] = [col.as_dict() for col in value]
            elif field_name in ("actions_row", "actions_table"):
                result[field_name] = [act.as_dict() for act in value]
            elif value is not None:
                result[field_name] = value
        return result
