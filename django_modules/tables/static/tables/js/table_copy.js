// ========== Тултипы Bootstrap ==========
function initTooltips() {
    document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(el => {
        if (bootstrap.Tooltip.getInstance(el)) return;
        new bootstrap.Tooltip(el);
    });
}

// ========== Копирование ячеек (делегирование на body) ==========
let copyTooltip = null;
let copyTimeoutId = null;

document.body.addEventListener('click', async (event) => {
    // Не копируем при клике на ссылки, кнопки, input, иконки
    if (event.target.closest('a, button, input, .btn, .dropdown')) return;

    // Ищем ячейку с data-copy
    const td = event.target.closest('td[data-copy]');
    if (!td) return;

    // Берем значение для копирования
    const copyValue = td.getAttribute('data-copy');
    const text = copyValue ? copyValue : td.textContent.trim();
    if (!text) return;

    try {
        await navigator.clipboard.writeText(text);

        // Удаляем предыдущий тултип
        if (copyTooltip) {
            copyTooltip.dispose();
            clearTimeout(copyTimeoutId);
        }

        // Создаем новый тултип
        copyTooltip = new bootstrap.Tooltip(td, {
            title: 'Скопировано: ' + text.substring(0, 20) + (text.length > 20 ? '…' : ''),
            placement: 'top',
            trigger: 'manual',
            customClass: 'copy-tooltip'
        });

        copyTooltip.show();

        // Автоскрытие через 1.5 секунды
        copyTimeoutId = setTimeout(() => {
            copyTooltip.hide();
            copyTooltip.dispose();
            copyTooltip = null;
        }, 1500);

    } catch (err) {
        console.error('Ошибка копирования:', err);
    }
});



// ========== Инициализация ==========
document.addEventListener('DOMContentLoaded', () => {
    initTooltips();
    // initCopyCursor();
});

document.body.addEventListener('htmx:afterSettle', () => {
    initTooltips();
    // initCopyCursor();
});