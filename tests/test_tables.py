"""Тесты расширения tables: конфиг, рендер, сортировка, права и экспорт."""

import uuid
from urllib.parse import parse_qs, urlparse

import pytest
from django.contrib.auth.models import AnonymousUser
from django.template import Context, Template
from django.template.loader import render_to_string
from django.test import RequestFactory

from django_modules.tables import (
    ActionRowBadge,
    ActionRowHtmx,
    ActionRowLink,
    ActionTableColumns,
    ActionTableExport,
    Column,
    TableConfig,
    build_sort_url,
    resolve_sort,
    toggle_sort,
)


class Row:
    """Простой объект строки таблицы."""

    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)


def render_table(config: TableConfig, items=None, context=None) -> str:
    """Рендерит tables/components/table.html с конфигом и строками."""
    data = config.as_dict()
    if items is not None:
        data["items"] = items
    ctx = {"table": data}
    if context:
        ctx.update(context)
    return render_to_string("tables/components/table.html", ctx)


def columns_with_actions():
    return [Column(id="name", label="Имя"), Column(id="actions", label="", type="actions")]


# ── DOM и конфиг ─────────────────────────────────────────────────


def test_no_hardcoded_container_ids():
    html = render_table(
        TableConfig(
            title="T",
            table_id="demo",
            columns=[Column(id="name", label="Имя")],
            empty_message="Нет данных",
        )
    )
    assert 'id="list-table-container"' not in html
    assert 'id="list-table-body"' not in html


def test_table_id_derived_from_target():
    cfg = TableConfig(title="T", columns=[])
    assert cfg.table_id == "list-table-container"

    cfg2 = TableConfig(title="T", target="#tab-content", columns=[])
    assert cfg2.table_id == "tab-content"


def test_invalid_table_id_raises():
    with pytest.raises(ValueError, match="table_id"):
        TableConfig(title="T", table_id="a b")


def test_row_clickable_requires_url():
    with pytest.raises(ValueError, match="row_click_url"):
        TableConfig(title="T", columns=[], row_clickable=True)


def test_header_renders_without_title():
    cfg = TableConfig(
        title="",
        table_id="demo",
        columns=[Column(id="name", label="Имя")],
        actions_table=[ActionTableColumns()],
        empty_message="Нет данных",
    )
    html = render_table(cfg, [Row(name="Строка")])
    assert "card-header" in html
    assert 'id="columns-selector-demo"' in html


def test_header_absent_without_title_and_actions():
    cfg = TableConfig(title="", table_id="demo", columns=[Column(id="name", label="Имя")])
    assert "card-header" not in render_table(cfg)


# ── Ячейки и колонки ─────────────────────────────────────────────


def test_cell_zero_and_none_are_not_replaced_with_dash():
    cfg = TableConfig(
        title="T",
        table_id="demo",
        columns=[
            Column(id="count", label="Кол-во", type="text"),
            Column(id="empty", label="Пусто", type="text"),
            Column(id="none", label="None", type="text"),
            Column(id="flag", label="Флаг", type="badge"),
        ],
        empty_message="Нет данных",
    )
    html = render_table(cfg, [Row(count=0, empty="", none=None, flag=False)])
    assert 'title="0">0<' in html
    assert 'title="-">-<' in html
    assert ">Нет<" in html


def test_icon_text_column_uses_link_field():
    class LinkedRow:
        def __init__(self):
            self.name = "Объект"
            self.get_url = "/objects/1/"

    cfg = TableConfig(
        title="T",
        table_id="demo",
        columns=[Column(id="name", label="Имя", type="icon_text", link_field="get_url")],
    )
    html = render_table(cfg, [LinkedRow()])
    assert '<a href="/objects/1/"' in html


def test_column_align_renders_wrapper():
    cfg = TableConfig(
        title="T",
        table_id="demo",
        columns=[
            Column(id="a", label="A"),
            Column(id="b", label="B", align="center"),
            Column(id="c", label="C", align="end"),
        ],
        empty_message="Нет данных",
    )
    html = render_table(cfg, [Row(a=1, b=2, c=3)])
    assert html.count("justify-content-center") == 2  # th + td
    assert html.count("justify-content-end") == 2


def test_column_invalid_type_and_align():
    with pytest.raises(ValueError, match="type"):
        Column(id="x", label="X", type="textt")

    with pytest.raises(ValueError, match="align"):
        Column(id="x", label="X", align="middle")


# ── Сортировка ───────────────────────────────────────────────────


def test_resolve_sort():
    cfg = TableConfig(title="T", columns=[Column(id="name", label="Имя", sort="name")])
    assert resolve_sort(cfg, "name") == "name"
    assert resolve_sort(cfg, "-name") == "-name"
    assert resolve_sort(cfg, "other") == ""
    assert resolve_sort(cfg, "", default="name") == "name"


def test_toggle_sort():
    assert toggle_sort("name", "name") == "-name"
    assert toggle_sort("-name", "name") == "name"


def test_build_sort_url_preserves_get_and_drops_page():
    request = RequestFactory().get("/p/", {"q": "x", "per_page": "50", "page": "2"})
    url = build_sort_url(request, page_url="/p/", current_sort="", column_sort="name")
    parsed = urlparse(url)
    assert parsed.path == "/p/"
    assert parse_qs(parsed.query) == {"q": ["x"], "per_page": ["50"], "sort": ["name"]}


# ── Действия ─────────────────────────────────────────────────────


def test_broken_action_url_not_rendered():
    cfg = TableConfig(
        title="T",
        table_id="demo",
        columns=columns_with_actions(),
        actions_row=[ActionRowLink(label="Битая", url="does:notexist")],
        empty_message="Нет данных",
    )
    html = render_table(cfg, [Row(uuid=uuid.uuid4(), name="Строка")])
    assert "Битая" not in html


def test_valid_action_url_rendered():
    cfg = TableConfig(
        title="T",
        table_id="demo",
        columns=columns_with_actions(),
        actions_row=[ActionRowLink(label="Перейти", url="prefix_detail")],
        empty_message="Нет данных",
    )
    html = render_table(cfg, [Row(uuid=uuid.uuid4(), name="Строка")])
    assert "/prefix/" in html


def test_htmx_and_badge_actions_render():
    cfg = TableConfig(
        title="T",
        table_id="demo",
        columns=columns_with_actions(),
        actions_row=[
            ActionRowHtmx(
                label="Удалить",
                url="prefix_detail",
                target="#list-container",
                method="POST",
                confirm="Удалить?",
            ),
            ActionRowBadge(label="Бейдж", url="prefix_detail"),
        ],
        empty_message="Нет данных",
    )
    html = render_table(cfg, [Row(uuid=uuid.uuid4(), name="Строка")])

    assert 'hx-post="/prefix/' in html
    assert 'hx-target="#list-container"' in html
    assert 'hx-confirm="Удалить?"' in html
    assert "badge bg-secondary" in html
    assert "Бейдж" in html


def test_export_filename_is_escaped():
    cfg = TableConfig(
        title="T",
        table_id="demo",
        columns=[Column(id="name", label="Имя")],
        actions_table=[ActionTableExport(filename="a'b")],
        empty_message="Нет данных",
    )
    html = render_table(cfg, [Row(name="Строка")])
    assert "&#x27;" in html
    assert "a'b.csv" not in html


# ── Права, пустое состояние и счётчик ────────────────────────────


def test_permission_block_for_anonymous():
    request = RequestFactory().get("/")
    request.user = AnonymousUser()
    cfg = TableConfig(
        title="T",
        table_id="demo",
        permission="tests.view_row",
        columns=[Column(id="name", label="Имя")],
        empty_message="Нет данных",
    )
    html = render_table(cfg, context={"request": request})
    assert "Недостаточно прав" in html


def test_missing_request_does_not_crash():
    cfg = TableConfig(
        title="T",
        table_id="demo",
        permission="tests.view_row",
        columns=[Column(id="name", label="Имя")],
        empty_message="Нет данных",
    )
    html = render_table(cfg, [Row(name="Строка")])
    assert "Недостаточно прав" in html


def test_empty_state_message():
    cfg = TableConfig(
        title="T",
        table_id="demo",
        columns=[Column(id="name", label="Имя")],
        empty_message="Пусто!",
    )
    html = render_table(cfg, [])
    assert "Пусто!" in html


def test_plural_ru_tag():
    template = Template("{% load table_tags %}{% plural_ru count 'запись' 'записи' 'записей' %}")
    assert template.render(Context({"count": 1})) == "1 запись"
    assert template.render(Context({"count": 2})) == "2 записи"
    assert template.render(Context({"count": 5})) == "5 записей"
    assert template.render(Context({"count": 11})) == "11 записей"
    assert template.render(Context({"count": 21})) == "21 запись"


def test_check_perm_falls_back_without_rules(monkeypatch, user):
    from django.contrib.auth.models import Permission
    from django_modules.tables.templatetags import table_tags

    permission = Permission.objects.get(codename="view_group")
    user.user_permissions.add(permission)
    request = RequestFactory().get("/")
    request.user = user

    monkeypatch.setattr(table_tags, "rules_lib", None)
    template = Template(
        "{% load table_tags %}{% check_perm 'auth.view_group' as ok %}{{ ok }}"
    )
    assert template.render(Context({"request": request})) == "True"
