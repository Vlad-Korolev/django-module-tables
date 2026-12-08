/**
 * Экспорт таблицы в CSV, Excel, HTML.
 * Используется кнопкой TableAction type="export".
 * Экспортирует только видимые колонки текущей страницы.
 */
(function() {
    'use strict';

    /**
     * Экранирует значение для CSV: всегда в кавычках, внутренние кавычки удваиваются.
     * @param {*} value
     * @returns {string}
     */
    function csvCell(value) {
        return `"${String(value == null ? '' : value).replace(/"/g, '""')}"`;
    }

    /**
     * Собирает видимые заголовки и строки таблицы.
     * @param {HTMLTableElement} table
     * @returns {{ headers: string[], rows: string[] }}
     */
    function getTableData(table) {
        const headers = [];
        const colIds = [];

        // Собираем заголовки видимых колонок (исключая actions)
        table.querySelectorAll('thead [data-col]').forEach(th => {
            if (th.style.display === 'none') return;
            const id = th.getAttribute('data-col');
            if (id === 'actions') return;  // колонка действий не экспортируется
            const label = th.textContent
                .replace(/[↑↓↕]/g, '')
                .replace(/\s+/g, ' ')
                .trim();
            headers.push(label);
            colIds.push(id);
        });

        if (headers.length === 0) return { headers: [], rows: [] };

        // Собираем строки
        const rows = [];
        table.querySelectorAll('tbody tr').forEach(tr => {
            const row = [];
            colIds.forEach(colId => {
                const td = tr.querySelector(`td[data-col="${colId}"]`);
                if (td && td.style.display !== 'none') {
                    // Пытаемся взять скрытый текст для иконок (active)
                    const exportSpan = td.querySelector('.export-text');
                    let text;
                    if (exportSpan) {
                        text = exportSpan.textContent.trim();
                    } else {
                        text = td.textContent.replace(/\s+/g, ' ').trim();
                    }
                    row.push(csvCell(text));
                } else {
                    row.push('');
                }
            });
            // Добавляем только непустые строки
            if (row.some(cell => cell !== '')) {
                rows.push(row.join(','));
            }
        });

        return { headers, rows };
    }

    /**
     * Скачивает файл.
     * @param {string} content - содержимое файла
     * @param {string} filename - имя файла
     * @param {string} mimeType - MIME-тип
     */
    function downloadFile(content, filename, mimeType) {
        const blob = new Blob([content], { type: mimeType });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    }

    /**
     * Подготавливает клон таблицы для Excel/HTML: удаляет скрытые колонки,
     * колонку действий, заменяет иконки на текст, убирает ссылки.
     * @param {HTMLTableElement} table
     * @returns {HTMLTableElement} клон таблицы
     */
    function prepareClone(table) {
        const clone = table.cloneNode(true);

        // Удаляем скрытые колонки
        clone.querySelectorAll('[data-col]').forEach(el => {
            if (el.style.display === 'none') el.remove();
        });

        // Удаляем колонку действий
        clone.querySelectorAll('[data-col="actions"]').forEach(el => el.remove());

        // Заменяем иконки active на текст
        clone.querySelectorAll('td[data-col="active"]').forEach(td => {
            if (td.querySelector('.bi-check-circle-fill')) {
                td.textContent = 'Да';
            } else if (td.querySelector('.bi-x-circle')) {
                td.textContent = 'Нет';
            }
        });

        // Заменяем ссылки на текст
        clone.querySelectorAll('a').forEach(a => {
            a.replaceWith(a.textContent);
        });

        // Удаляем кнопки
        clone.querySelectorAll('button').forEach(btn => btn.remove());

        return clone;
    }

    /**
     * Экспорт в CSV.
     * @param {string} tableId - data-table-id таблицы
     * @param {string} filename - имя файла
     */
    function exportTableToCSV(tableId, filename) {
        const table = document.querySelector(`[data-table-id="${tableId}"]`);
        if (!table) {
            console.error('Таблица не найдена:', tableId);
            return;
        }

        const { headers, rows } = getTableData(table);
        if (headers.length === 0) return;

        // BOM для корректного открытия в Excel
        const bom = '\uFEFF';
        const headerRow = headers.map(csvCell).join(',');
        const csv = bom + headerRow + '\n' + rows.join('\n');

        downloadFile(csv, filename, 'text/csv;charset=utf-8;');
    }

    /**
     * Экспорт в Excel (XLS — HTML-таблица).
     * @param {string} tableId - data-table-id таблицы
     * @param {string} filename - имя файла
     */
    function exportTableToXLSX(tableId, filename) {
        const table = document.querySelector(`[data-table-id="${tableId}"]`);
        if (!table) return;

        const clone = prepareClone(table);

        const html = `
            <html xmlns:o="urn:schemas-microsoft-com:office:office"
                  xmlns:x="urn:schemas-microsoft-com:office:excel"
                  xmlns="http://www.w3.org/TR/REC-html40">
            <head><meta charset="UTF-8"></head>
            <body>${clone.outerHTML}</body>
            </html>
        `;

        downloadFile(html, filename, 'application/vnd.ms-excel;charset=utf-8;');
    }

    /**
     * Экспорт в HTML.
     * @param {string} tableId - data-table-id таблицы
     * @param {string} filename - имя файла
     */
    function exportTableToHTML(tableId, filename) {
        const table = document.querySelector(`[data-table-id="${tableId}"]`);
        if (!table) return;

        const clone = prepareClone(table);

        const styles = `
            <style>
                table { border-collapse: collapse; width: 100%; }
                th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
                th { background-color: #f5f5f5; }
            </style>
        `;

        const html = `<!DOCTYPE html><html><head><meta charset="UTF-8"><title>${filename}</title>${styles}</head><body>${clone.outerHTML}</body></html>`;

        downloadFile(html, filename, 'text/html;charset=utf-8;');
    }

    // Глобальные функции
    window.exportTableToCSV = exportTableToCSV;
    window.exportTableToXLSX = exportTableToXLSX;
    window.exportTableToHTML = exportTableToHTML;

    document.addEventListener('click', function (event) {
        var button = event.target.closest('[data-table-export]');
        if (!button) {
            return;
        }
        var tableId = button.getAttribute('data-table-id');
        var filename = button.getAttribute('data-export-name');
        var format = button.getAttribute('data-table-export');
        if (!tableId || !filename) {
            return;
        }
        if (format === 'csv') {
            exportTableToCSV(tableId, filename);
        } else if (format === 'xlsx') {
            exportTableToXLSX(tableId, filename);
        } else if (format === 'html') {
            exportTableToHTML(tableId, filename);
        }
    });
})();