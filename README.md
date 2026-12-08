# tables — таблицы

> Готовое к копированию Django-приложение: папка `tables/` копируется в `apps/modules/tables/`. Пагинация опционально требует `paginator/`.

Декларативные таблицы списков: колонки, сортировка, действия строк и шапки,
пустые состояния, проверка прав, выбор видимых колонок и экспорт CSV/Excel/HTML.

Таблица описывается `TableConfig` и `Column`; рендер — один шаблон
`tables/components/table.html`. Своей вёрстки таблиц в приложениях быть не
должно.

## Возможности

- Типы колонок: `text`, `badge`, `status`, `date`, `active`, `actions`,
  `icon_text`, `icon`.
- Сортировка по белому списку `Column.sort`, сохранение GET-параметров.
- Действия строки: ссылка, модалка; действия шапки: ссылка, модалка,
  экспорт, выбор колонок.
- Проверка права на таблицу и на каждое действие.
- HTMX-навигация и пагинация (через скопированный `paginator/`).
- Экспорт CSV/Excel/HTML на клиенте.
- Пустое состояние и состояние «нет прав».

## Состав

```text
tables/
├── config/
│   ├── table.py          # Column, TableConfig
│   ├── actions_row.py    # ActionRowLink, ActionRowModal
│   └── actions_table.py  # ActionTableLink/Modal/Export/Columns
├── templatetags/table_tags.py
├── utils/sorting.py      # resolve_sort, toggle_sort, build_sort_url
├── templates/tables/
│   ├── components/table.html
│   └── blocks/{cell,empty,permission}.html,
│       blocks/actions/{row,table}/*.html
└── static/tables/js/{table_columns,table_copy,table_csv}.js
```

## Копирование в проект

Скопируйте папку `tables/` из этого репозитория в `apps/modules/tables/`
проекта:

```powershell
Copy-Item -Recurse ".\tables" "D:\path\to\project\apps\modules\tables"
```

`apps/modules/__init__.py` — пустой файл (создайте, если его нет).

```python
INSTALLED_APPS += ["apps.modules.tables"]
```

Импорты в проекте:

```python
from apps.modules.tables import ...
```

`AppConfig.name` вычисляется через `__package__`, поэтому приложение работает
по любому пути: важно, чтобы импорт и запись в `INSTALLED_APPS` совпадали.

Для пагинации скопируйте также `paginator/` в `apps/modules/paginator/`.

## Быстрый старт

```python
from apps.modules.tables import (
    ActionRowLink, ActionRowModal, ActionTableExport,
    Column, TableConfig, resolve_sort,
)

table = TableConfig(
    title="Подсети",
    target="#list-table-container",
    page_url=request.path,
    sort=resolve_sort(...),
    columns=[
        Column(id="name", label="Имя", sort="name", copy=True),
        Column(id="vlan", label="VLAN", type="badge", sort="vlan"),
        Column(id="status", label="Статус", type="status", align="center"),
        Column(id="actions", label="", type="actions", align="end"),
    ],
    actions_row=[
        ActionRowLink(label="Открыть", url="ipam:prefix_detail"),
        ActionRowModal(label="Изменить", url="ipam:prefix_edit", modal_id="#prefixModal"),
    ],
    actions_table=[ActionTableExport(filename="prefixes")],
    empty_message="Подсетей нет",
    empty_hint="Добавьте первую подсеть",
)
```

```django
{% include "tables/components/table.html" with table=table pagination=pagination %}
```

`table` — это `TableConfig.as_dict()` (или сам конфиг: шаблон читает атрибуты
одинаково). `pagination` — `PaginatorConfig.as_dict()` из `paginator`.

## `TableConfig`

| Поле | По умолчанию | Назначение |
|---|---|---|
| `title` | — | Заголовок карточки |
| `table_id` | из `target` | id для экспорта и настроек колонок |
| `icon` | `bi-table` | Иконка заголовка |
| `columns` | `[]` | `list[Column]` |
| `permission` | `None` | Право на просмотр (`rules`/Django) |
| `permission_message`, `permission_hint` | | Текст без прав |
| `actions_table`, `actions_row` | `[]` | Действия |
| `target` | `#list-table-container` | HTMX-цель |
| `include` | `""` | `hx-include` |
| `page_url`, `sort` | `""` | URL и текущая сортировка |
| `sortable` | `True` | Разрешить сортировку |
| `empty_message`, `empty_hint`, `empty_link`, `empty_icon` | | Пустое состояние |
| `row_clickable`, `row_click_url`, `row_click_url_param` | | Кликабельные строки |
| `row_click_target`, `row_click_modal` | | Куда открывать строку |
| `items`, `paginator`, `is_paginated` | | Данные |
| `extra_html` | `""` | Доп. HTML после таблицы |

`table_id` выводится из `target` (`#list-table-container` →
`list-table-container`) и проверяется на `[A-Za-z0-9_-]+`.

## `Column`

| Поле | Назначение |
|---|---|
| `id` | Имя атрибута объекта (может быть путём `author.name`) |
| `label` | Заголовок |
| `type` | `text`, `badge`, `status`, `date`, `active`, `actions`, `icon_text`, `icon` |
| `sort` | Поле сортировки; `None` — не сортируется |
| `icon`, `icon_field`, `icon_class_field`, `title_field` | Иконки |
| `td_class`, `th_class`, `align` | Оформление (`start`/`center`/`end`) |
| `copy`, `copy_data` | Копирование значения |
| `badge_class_field` | Поле с CSS-классами бейджа |
| `link_field` | Поле с URL для `icon_text` |

Тип `status` ожидает у объекта `status_color`, `status_icon`, `status_display`.
Тип `active` — булево поле `active`. Тип `icon` — `icon_field`/`icon` и
`icon_class_field`/`title_field`.

## Действия

```python
ActionRowLink(label="Открыть", url="ipam:prefix_detail")           # item.uuid
ActionRowLink(label="Открыть", url="ipam:prefix_detail", url_param="pk")
ActionRowModal(label="Изменить", url="ipam:prefix_edit", modal_id="#prefixModal")
ActionRowHtmx(label="Удалить", url="ipam:prefix_delete", target="#list-container", confirm="Удалить?")
ActionRowBadge(label="Открыть", url="ipam:prefix_detail")
ActionTableLink(label="Создать", url="/prefixes/create/")
ActionTableModal(label="Импорт", url="/prefixes/import/", modal_id="#importModal")
ActionTableExport(filename="prefixes")
ActionTableColumns()
```

URL строится так: `url_value` → `item|getattr:url_param` → `item.uuid`.
Битая ссылка не рендерится (`{% url ... as %}` возвращает пусто).

`permission` действия проверяется тегом `check_perm`. Если установлен
`django-rules` — используется он (включая объектные права); иначе
`user.has_perm(permission, obj)`.

## Сортировка

```python
allowed = allowed_sorts(table)          # поля из Column.sort
current = resolve_sort(table, request.GET.get("sort"), default="name")
next_url = build_sort_url(request, page_url=request.path,
                          current_sort=current, column_sort="name")
```

`sort_url` в шаблоне вызывает `build_sort_url`, сохраняет `q`, `f_*`,
`per_page` и удаляет `page`.

## Экспорт

`ActionTableExport` рендерит dropdown с `data-table-export="csv|xlsx|html"`;
`table_csv.js` собирает данные из DOM. Значения `False/True` в ячейке
дублируются скрытым `.export-text` («Нет»/«Да»).

## Права

- `TableConfig.permission` — один раз на таблицу; при отказе рендерится
  `tables/blocks/permission.html`.
- `action.permission` — на каждое действие.
- Анонимный пользователь всегда не имеет прав.
- `django-rules` опционален: без него работают стандартные права Django.

## Тесты

```bash
pip install -r requirements-dev.txt
pytest tests/test_tables.py
```

## Требования

- Django ≥ 4.2, Bootstrap 5.3, Bootstrap Icons;
- HTMX 1.9+ — сортировка и переходы;
- `apps.modules.paginator` — если нужна пагинация;
- `django-rules` — опционально.

## Миграция из `apps.extensions`

Импорты: `apps.extensions.tables...` → `apps.modules.tables...`.

Старые пути шаблонов:

| Было | Стало |
|---|---|
| `tables/table.html` | `tables/components/table.html` |
| `tables/cell.html` | `tables/blocks/cell.html` |
| `tables/empty.html` | `tables/blocks/empty.html` |
| `tables/permission.html` | `tables/blocks/permission.html` |
| `tables/actions/**` | `tables/blocks/actions/**` |

Тег `russian_plural` заменён на `{% plural_ru %}` из `table_tags`;
`item.get_documents_url` — на `Column.link_field`.

## Обновление копии

1. Возьмите новый тег в этом репозитории.
2. Сравните папку модуля с копией в проекте.
3. Перенесите изменения, сохранив локальные правки проекта.
4. Обновите `UPSTREAM.md` в копии и прогоните тесты проекта.

## Ограничения

- `status`-колонка требует перечисленных атрибутов; для других контрактов
  используйте `text`/`badge`.
- Экспорт работает по видимым колонкам DOM; серверный экспорт не входит.
- Одна таблица — один `table_id`; при нескольких таблицах на странице
  задавайте id явно.

