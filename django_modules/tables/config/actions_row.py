# django_modules/tables/config/actions_row.py

"""Действия строки: ActionRowLink, ActionRowModal, ActionRowHtmx, ActionRowBadge."""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ActionRowBase:
    """Базовое действие в строке таблицы."""

    label: str = ""
    icon: str = ""
    css_class: str = "text-muted"

    kind: str = field(init=False, default="")
    template: str = field(init=False, default="")

    permission: Optional[str] = None  # имя разрешений, задаётся приложением

    def as_dict(self) -> dict:
        return {f: getattr(self, f) for f in self.__dataclass_fields__}


@dataclass
class ActionRowLink(ActionRowBase):
    """Ссылка. URL строится по url_value → url_param → item.uuid."""

    url: str = ""
    url_param: Optional[str] = None
    url_value: Optional[str] = None
    icon: str = "bi-link"

    kind: str = field(init=False, default="link")
    template: str = field(init=False, default="tables/blocks/actions/row/link.html")


@dataclass
class ActionRowModal(ActionRowBase):
    """Открывает модалку, содержимое подгружается через HTMX."""

    url: str = ""
    target: str = ""
    modal_id: str = ""
    url_param: Optional[str] = None
    url_value: Optional[str] = None
    auto_show: bool = True
    icon: str = "bi-pencil"

    kind: str = field(init=False, default="modal")
    template: str = field(init=False, default="tables/blocks/actions/row/modal.html")


@dataclass
class ActionRowHtmx(ActionRowBase):
    """HTMX-запрос (удаление, действие и т.п.)."""

    url: str = ""
    target: str = ""
    method: str = "GET"
    confirm: str = ""
    url_param: Optional[str] = None
    url_value: Optional[str] = None
    icon: str = "bi-lightning"

    kind: str = field(init=False, default="htmx")
    template: str = field(init=False, default="tables/blocks/actions/row/htmx.html")


@dataclass
class ActionRowBadge(ActionRowBase):
    """Ссылка в строке таблицы в виде бейджа с текстом."""

    url: str = ""
    url_param: Optional[str] = None
    url_value: Optional[str] = None
    icon: str = "bi-box-arrow-up-right"
    css_class: str = (
        "badge bg-secondary bg-opacity-10 text-secondary border border-secondary fw-normal"
    )

    kind: str = field(init=False, default="badge")
    template: str = field(init=False, default="tables/blocks/actions/row/badge.html")
