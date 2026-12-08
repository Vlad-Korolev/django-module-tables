// apps\tables\static\tables\js\table_columns.js

(function() {
    const STORAGE_KEY = 'table_visible_columns';

    /**
     * Получает сохранённые настройки видимости колонок.
     * Структура: { [tableId]: ["col1", "col2", ...], ... }
     */
    function loadAllSettings() {
        try {
            return JSON.parse(localStorage.getItem(STORAGE_KEY)) || {};
        } catch (e) {
            return {};
        }
    }

    /**
     * Сохраняет настройки видимости для конкретной таблицы.
     */
    function saveSettings(tableId, visibleColumns) {
        const all = loadAllSettings();
        all[tableId] = visibleColumns;
        try {
            localStorage.setItem(STORAGE_KEY, JSON.stringify(all));
        } catch (e) {}
    }

    /**
     * Загружает видимые колонки для таблицы.
     * Если сохранений нет — возвращает все колонки.
     */
    function loadVisibility(tableId, columns) {
        const all = loadAllSettings();
        const saved = all[tableId];
        if (saved && Array.isArray(saved) && saved.length > 0) {
            // Проверяем что сохранённые колонки ещё существуют
            const validIds = columns.map(c => c.id);
            return saved.filter(id => validIds.includes(id));
        }
        return columns.map(c => c.id);
    }

    /**
     * Извлекает ID таблицы из атрибута data-table-id.
     * Если атрибута нет — строит нейтральный ключ из URL (без привязки к приложению).
     */
    function getTableId(table) {
        const attrId = table.getAttribute('data-table-id');
        if (attrId) return attrId;

        const path = window.location.pathname.replace(/\/+/g, '_').replace(/^_+|_+$/g, '') || 'table';
        return `table_${path}`;
    }

    /**
     * Собирает список колонок из thead.
     */
    function getColumns(table) {
        const cols = [];
        table.querySelectorAll('thead [data-col]').forEach(th => {
            const id = th.getAttribute('data-col');
            if (cols.find(c => c.id === id)) return;
            const label = th.textContent
                .replace(/[↑↓↕]/g, '')
                .replace(/\s+/g, ' ')
                .trim();
            cols.push({ id, label: label || id });
        });
        return cols;
    }

    /**
     * Строит чекбоксы выбора колонок в контейнере.
     */
    function buildSelector(container, columns, table, tableId) {
        if (!container) return;

        // Если нет колонок — показываем сообщение
        if (columns.length === 0) {
            container.innerHTML = `
                <div class="text-muted text-center p-3">
                    <i class="bi bi-info-circle"></i> Колонки отсутствуют
                </div>
            `;
            return;
        }

        const visibleColumns = loadVisibility(tableId, columns);

        container.innerHTML = columns.map(col => `
            <div class="form-switch black-switch">
                <input class="form-check-input column-toggle" type="checkbox"
                       value="${col.id}" id="col-${tableId}-${col.id}"
                       ${visibleColumns.includes(col.id) ? 'checked' : ''}>
                <label class="form-check-label" for="col-${tableId}-${col.id}">${col.label}</label>
            </div>
        `).join('');

        container.querySelectorAll('.column-toggle').forEach(cb => {
            cb.addEventListener('change', function() {
                const newVisible = Array.from(
                    container.querySelectorAll('.column-toggle:checked')
                ).map(cb => cb.value);
                saveSettings(tableId, newVisible);
                applyVisibility(table, columns, newVisible);
            });
        });

        applyVisibility(table, columns, visibleColumns);
    }

    /**
     * Применяет видимость колонок к DOM.
     */
    function applyVisibility(table, columns, visibleColumns) {
        columns.forEach(col => {
            const visible = visibleColumns.includes(col.id);
            table.querySelectorAll(`[data-col="${col.id}"]`).forEach(el => {
                el.style.display = visible ? '' : 'none';
            });
        });

        // Обновляем colspan у пустой строки
        const emptyCell = table.querySelector('tbody td[colspan]');
        if (emptyCell) {
            const totalCols = table.querySelectorAll('thead th').length;
            const hiddenCount = columns.length - visibleColumns.length;
            emptyCell.setAttribute('colspan', totalCols - hiddenCount);
        }
    }

    /**
     * Инициализирует одну таблицу.
     */
    function initTable(table) {
        if (table.hasAttribute('data-columns-initialized')) return;
        table.setAttribute('data-columns-initialized', 'true');

        const tableId = getTableId(table);
        const selectorId = table.getAttribute('data-columns-selector') || 'columns-selector';
        const container = document.getElementById(selectorId);
        if (!container) return;

        const columns = getColumns(table);
        buildSelector(container, columns, table, tableId);
    }

    /**
     * Инициализирует все таблицы на странице.
     */
    function initAll() {
        document.querySelectorAll('table').forEach(table => {
            if (table.querySelector('thead [data-col]')) {
                initTable(table);
            } else {
                // Если таблица не имеет колонок с data-col, но контейнер существует
                const selectorId = table.getAttribute('data-columns-selector') || 'columns-selector';
                const container = document.getElementById(selectorId);
                if (container && !container.hasChildNodes()) {
                    container.innerHTML = `
                        <div class="text-muted text-center p-3">
                            <i class="bi bi-info-circle"></i> Колонки отсутствуют
                        </div>
                    `;
                }
            }
        });
    }

    // Запуск при загрузке
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initAll);
    } else {
        initAll();
    }

    // Перед HTMX-заменой снимаем флаг с таблиц, которые будут заменены
    document.body.addEventListener('htmx:beforeSwap', function(event) {
        const table = event.target.querySelector?.('table') || event.target.closest?.('table');
        if (table) {
            table.removeAttribute('data-columns-initialized');
        }
    });

    // После HTMX-обновления перезапускаем
    document.body.addEventListener('htmx:afterSettle', function() {
        document.querySelectorAll('table[data-columns-initialized]').forEach(table => {
            table.removeAttribute('data-columns-initialized');
        });
        initAll();
    });
})();