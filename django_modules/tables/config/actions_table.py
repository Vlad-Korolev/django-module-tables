# django_modules/tables/config/actions_table.py

"""Действия шапки таблицы: ActionTableModal, ActionTableLink,
ActionTableExport, ActionTableColumns."""

from typing import Optional

from dataclasses import dataclass, field


@dataclass
class ActionTableBase:
    """Базовое действие со всей таблицей."""

    label: str = ""
    icon: str = ""
    """Используемая иконка bootstrap"""
    css_class: str = ""
    permission: Optional[str] = None  # ← добавить
    """Разрешения"""
    table_empty: bool = False
    """Флаг: работа с пустой таблицей"""

    kind: str = field(init=False, default="")
    template: str = field(init=False, default="")

    def as_dict(self) -> dict:
        return {f: getattr(self, f) for f in self.__dataclass_fields__}


@dataclass
class ActionTableModal(ActionTableBase):
    """Открывает модалку, содержимое подгружается через HTMX."""

    url: str = ""
    target: str = ""
    modal_id: str = ""
    url_value: Optional[str] = None
    icon: str = "bi-pencil"

    kind: str = field(init=False, default="modal")
    template: str = field(init=False, default="tables/blocks/actions/table/modal.html")


@dataclass
class ActionTableLink(ActionTableBase):
    """Обычная ссылка."""

    url: str = ""
    icon: str = "bi-link"

    kind: str = field(init=False, default="link")
    template: str = field(init=False, default="tables/blocks/actions/table/link.html")


@dataclass
class ActionTableExport(ActionTableBase):
    """Экспорт таблицы в CSV / Excel / HTML."""

    filename: str = ""
    icon: str = "bi-download"

    kind: str = field(init=False, default="export")
    template: str = field(init=False, default="tables/blocks/actions/table/export.html")


@dataclass
class ActionTableColumns(ActionTableBase):
    """Выбор видимых колонок."""

    icon: str = "bi-layout-three-columns"

    kind: str = field(init=False, default="columns")
    template: str = field(init=False, default="tables/blocks/actions/table/columns.html")
