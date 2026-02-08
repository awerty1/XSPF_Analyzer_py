"""
Главный файл для запуска программы работы с XSPF плейлистами.
"""

import os
import sys
import time
import ctypes
import traceback
import datetime
from typing import List, Dict, Tuple

from config import *
from playlist_analyzer import *
from config_manager import config_manager

# ========== КОНСТАНТЫ ДЛЯ ОФОРМЛЕНИЯ ==========
PROGRAM_HEADER_WIDTH = 60
STATS_TABLE_WIDTH = 40
PROGRESS_BAR_LENGTH = 40

# Максимальные длины строк для отображения
MAX_PATH_DISPLAY_LENGTH = 50
MAX_PATH_DISPLAY_TRUNCATED_LENGTH = MAX_PATH_DISPLAY_LENGTH - 3
MAX_ITEM_DISPLAY_LENGTH = 55
MAX_ITEM_DISPLAY_TRUNCATED_LENGTH = MAX_ITEM_DISPLAY_LENGTH - 3

# Количество элементов для отображения
MAX_INFO_ITEMS_TO_SHOW = 5

# ========== КОНСТАНТЫ ДЛЯ ВРЕМЕНИ ==========
EXIT_COUNTDOWN_SECONDS = 3


class Color:
    """ANSI цветовые коды для терминала."""
    # Цвета текста
    BLACK = '\033[30m'
    RED = '\033[31m'
    GREEN = '\033[32m'
    YELLOW = '\033[33m'
    BLUE = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN = '\033[36m'
    WHITE = '\033[37m'

    # Яркие цвета
    BRIGHT_BLACK = '\033[90m'
    BRIGHT_RED = '\033[91m'
    BRIGHT_GREEN = '\033[92m'
    BRIGHT_YELLOW = '\033[93m'
    BRIGHT_BLUE = '\033[94m'
    BRIGHT_MAGENTA = '\033[95m'
    BRIGHT_CYAN = '\033[96m'
    BRIGHT_WHITE = '\033[97m'

    # Стили
    BOLD = '\033[1m'
    DIM = '\033[2m'
    UNDERLINE = '\033[4m'
    BLINK = '\033[5m'
    REVERSE = '\033[7m'
    HIDDEN = '\033[8m'

    # Сброс
    RESET = '\033[0m'


def color_text(text: str, color_code: str) -> str:
    """Добавляет цвет к тексту."""
    return f"{color_code}{text}{Color.RESET}"


def clear_screen():
    """Очищает экран консоли."""
    os.system('cls' if os.name == 'nt' else 'clear')


def print_header() -> None:
    """Вывод заголовка программы."""
    clear_screen()

    print(color_text("=" * PROGRAM_HEADER_WIDTH, Color.CYAN + Color.BOLD))
    print(color_text("         XSPF PLAYLIST TOOL", Color.CYAN + Color.BOLD))
    print(color_text("=" * PROGRAM_HEADER_WIDTH, Color.CYAN + Color.BOLD))

    current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(color_text(f"Версия: 1.0 | Время: {current_time}", Color.DIM))
    print(color_text(f"Директория: {config_manager.exe_dir}", Color.DIM))
    print()


def print_section(title: str, color: str = Color.CYAN) -> None:
    """Печатает секцию с заголовком."""
    print()
    print(color_text("=" * PROGRAM_HEADER_WIDTH, color))
    print(color_text(f"  {title}", color + Color.BOLD))
    print(color_text("=" * PROGRAM_HEADER_WIDTH, color))
    print()


def print_table(data: List[List[str]], headers: List[str] = None,
                col_widths: List[int] = None, colors: List[str] = None) -> None:
    """Печатает таблицу."""
    if not data:
        return

    # Определяем ширины колонок
    if col_widths is None:
        col_widths = []
        for i in range(len(data[0])):
            col_width = max(len(str(row[i])) for row in data)
            if headers and i < len(headers):
                col_width = max(col_width, len(headers[i]))
            col_widths.append(col_width + 2)  # +2 для отступов

    if colors is None:
        colors = [Color.WHITE] * len(data[0])

    # Заголовок
    if headers:
        header_line = "  "
        for i, header in enumerate(headers):
            if i < len(col_widths):
                header_line += color_text(f"{header:<{col_widths[i]}}", Color.CYAN + Color.BOLD)
        print(header_line)

        separator_line = "  " + "─" * (sum(col_widths) + len(col_widths) - 2)
        print(color_text(separator_line, Color.DIM))

    # Данные
    for row in data:
        row_line = "  "
        for i, cell in enumerate(row):
            if i < len(col_widths) and i < len(colors):
                cell_str = str(cell)
                if len(cell_str) > col_widths[i] - 2:
                    cell_str = cell_str[:col_widths[i] - 5] + "..."
                row_line += color_text(f"{cell_str:<{col_widths[i]}}", colors[i])
        print(row_line)


def print_menu_item(number: str, title: str, description: str = "",
                    title_color: str = Color.WHITE) -> None:
    """Печатает пункт меню."""
    number_text = color_text(f"{number}.", Color.CYAN + Color.BOLD)
    title_text = color_text(title, title_color)

    if description:
        print(f"  {number_text} {title_text}")
        # Перенос описания на следующую строку с отступом
        desc_lines = description.split('\n')
        for line in desc_lines:
            print(color_text(f"      {line}", Color.DIM))
    else:
        print(f"  {number_text} {title_text}")


def display_menu() -> None:
    """Отображение меню программы."""
    print_header()

    # Текущие пути
    print_section("ТЕКУЩИЕ ПУТИ", Color.CYAN)

    paths_data = [
        ["📁", "Основной плейлист", get_first_playlist_path()],
        ["📁", "Второй плейлист", get_second_playlist_path()]
    ]

    for icon, name, path in paths_data:
        status = color_text("✓", Color.GREEN) if os.path.exists(path) else color_text("✗", Color.RED)
        path_display = path
        if len(path_display) > MAX_PATH_DISPLAY_LENGTH:
            path_display = "..." + path_display[-MAX_PATH_DISPLAY_TRUNCATED_LENGTH:]
        print(f"  {icon} {color_text(name, Color.CYAN)}: {path_display} {status}")

    # Проверка файлов
    exists1 = os.path.exists(get_first_playlist_path())
    exists2 = os.path.exists(get_second_playlist_path())

    if not exists1 or not exists2:
        print()
        print(color_text("⚠  ВНИМАНИЕ:", Color.YELLOW + Color.BOLD))
        if not exists1:
            print(color_text("  • Основной плейлист не найден", Color.YELLOW))
        if not exists2:
            print(color_text("  • Второй плейлист не найден", Color.YELLOW))
        print(color_text("  Используйте пункт 0 для настройки правильного пути", Color.DIM))

    # Меню
    print_section("МЕНЮ", Color.CYAN)

    menu_items = [
        ("0", "Редактировать конфигурационный файл",
         "Изменение всех путей и настроек программы", Color.YELLOW + Color.BOLD),
        ("1", "Анализ сломанных путей",
         "Анализирует все сломанные ссылки в плейлисте\n" +
         "и составляет подробный отчет о неработающих путях", Color.WHITE),
        ("2", "Простая замена путей",
         "Заменяет базовый путь до папки для всех файлов\n" +
         "подходит, когда все файлы находятся в одной директории", Color.WHITE),
        ("3", "Умная замена путей",
         "Ищет файлы по названию в указанной директории\n" +
         "и всех её подпапках, затем обновляет пути", Color.WHITE),
        ("4", "Сравнение двух плейлистов",
         "Находит различия между двумя XSPF файлами\n" +
         "определяет уникальные треки в каждом плейлисте", Color.WHITE),
        ("5", "Создание плейлиста из различий",
         "Создает новый XSPF файл на основе найденных различий\n" +
         "включает только уникальные треки из сравнения", Color.WHITE),
        ("6", "Обновить настройки из конфига",
         "Перезагружает настройки из config.ini\n" +
         "без перезапуска программы", Color.WHITE),
        ("7", "Показать текущие настройки",
         "Отображает все текущие пути, директории и файлы\n" +
         "с проверкой их существования", Color.WHITE),
        ("8", "Выход из программы",
         "Завершение работы с сохранением всех изменений", Color.RED + Color.BOLD)
    ]

    for number, title, description, color in menu_items:
        if number == "":
            print()  # Пустая строка для разделения
        else:
            print_menu_item(number, title, description, color)

    print()
    print(color_text("=" * PROGRAM_HEADER_WIDTH, Color.CYAN + Color.BOLD))


def get_user_choice() -> int:
    """Получение выбора пользователя."""
    while True:
        try:
            choice_str = input(color_text("\nВыберите вариант (0-8): ", Color.YELLOW + Color.BOLD)).strip()

            if not choice_str:
                print(color_text("Пожалуйста, введите число.", Color.RED))
                continue

            choice = int(choice_str)
            if 0 <= choice <= 8:
                return choice
            else:
                print(color_text("Пожалуйста, введите число от 0 до 8.", Color.RED))
        except ValueError:
            print(color_text("Пожалуйста, введите корректное число.", Color.RED))


def show_current_settings() -> None:
    """Показывает текущие настройки программы."""
    print_header()

    print_section("ТЕКУЩИЕ НАСТРОЙКИ ПРОГРАММЫ", Color.CYAN)

    # Информация о программе
    print(f"{color_text('•', Color.CYAN)} {color_text('Директория программы:', Color.DIM)}")
    print(f"  {config_manager.exe_dir}")

    print(f"{color_text('•', Color.CYAN)} {color_text('Конфигурационный файл:', Color.DIM)}")
    print(f"  {config_manager.config_path}")

    # Функция для печати таблицы с полными путями
    def print_table_with_full_paths(title, headers, data, col_widths):
        """Печатает таблицу с полными путями (без обрезки)."""
        print_section(title, Color.CYAN)

        # Рассчитываем максимальные длины
        max_lengths = [col_widths[i] for i in range(len(headers))]

        # Находим максимальную длину данных в каждой колонке
        for i in range(len(headers)):
            for row in data:
                cell_len = len(str(row[i]))
                if cell_len > max_lengths[i]:
                    max_lengths[i] = cell_len

        # Увеличиваем ширину колонок, чтобы вместить данные
        adjusted_widths = []
        for i, width in enumerate(col_widths):
            adjusted_widths.append(max(width, max_lengths[i] + 2))

        table_width = sum(adjusted_widths) + len(adjusted_widths) + 1

        # Верхняя рамка
        print("┌" + "─" * (table_width - 2) + "┐")

        # Заголовки (центрированные)
        header_line = "│"
        for i, header in enumerate(headers):
            padding = adjusted_widths[i] - len(header)
            left_pad = padding // 2
            right_pad = padding - left_pad
            centered = " " * left_pad + header + " " * right_pad
            header_line += color_text(centered, Color.CYAN + Color.BOLD) + "│"
        print(header_line)

        # Разделитель
        separator = "├"
        for width in adjusted_widths:
            separator += "─" * width + "┼"
        separator = separator[:-1] + "┤"
        print(separator)

        # Данные (полные пути без обрезки)
        for row in data:
            row_line = "│"
            for i, cell in enumerate(row):
                cell_text = str(cell)

                # Добавляем цвет
                if i == 0:  # Первая колонка - названия
                    colored_cell = color_text(cell_text.ljust(adjusted_widths[i]), Color.WHITE)
                elif "✓" in cell_text:
                    colored_cell = color_text(cell_text.ljust(adjusted_widths[i]), Color.GREEN)
                elif "✗" in cell_text:
                    colored_cell = color_text(cell_text.ljust(adjusted_widths[i]), Color.RED)
                elif "?" in cell_text:
                    colored_cell = color_text(cell_text.ljust(adjusted_widths[i]), Color.YELLOW)
                elif "−" in cell_text:
                    colored_cell = color_text(cell_text.ljust(adjusted_widths[i]), Color.DIM)
                else:
                    colored_cell = cell_text.ljust(adjusted_widths[i])

                row_line += colored_cell + "│"

            print(row_line)

        # Нижняя рамка
        print("└" + "─" * (table_width - 2) + "┘")

    # ПУТИ
    paths_info = [
        ("Основной плейлист", get_first_playlist_path()),
        ("Второй плейлист", get_second_playlist_path()),
        ("Плейлист разницы", get_diff_playlist_path()),
        ("Путь для замены", get_new_path()),
        ("Директория поиска", get_directory_path())
    ]

    paths_data = []
    for name, path in paths_info:
        if os.path.exists(path):
            status = "✓ Существует"
        elif path and not os.path.exists(path):
            if "плейлист" in name or "разницы" in name:
                status = "✗ Не найден"
            else:
                status = "? Не проверяется"
        else:
            status = "− Не задан"

        path_display = path if path else "(не задан)"
        paths_data.append([name, path_display, status])

    print_table_with_full_paths("ПУТИ",
                                ["Параметр", "Путь", "Статус"],
                                paths_data,
                                [20, 80, 20])

    # ФАЙЛЫ ОТЧЕТОВ
    report_files = [
        ("Отчет о сломанных ссылках", get_saved_file_path()),
        ("Файл различий", get_xspf_diff_path()),
        ("Файл ненайденных файлов", get_not_found_path())
    ]

    reports_data = []
    for name, path in report_files:
        path_display = path if path else "(не задан)"
        reports_data.append([name, path_display])

    print_table_with_full_paths("ФАЙЛЫ ОТЧЕТОВ",
                                ["Тип отчета", "Путь"],
                                reports_data,
                                [30, 90])

    # ДИРЕКТОРИИ
    directories = [
        ("Плейлисты", get_playlists_dir()),
        ("Отред. плейлисты", get_playlists_edited_dir()),
        ("Сломанные ссылки", get_broken_links_dir())
    ]

    dirs_data = []
    for name, path in directories:
        if os.path.exists(path):
            status = "✓ Существует"
        else:
            status = "✗ Не найдена"

        path_display = path if path else "(не задана)"
        dirs_data.append([name, path_display, status])

    print_table_with_full_paths("ДИРЕКТОРИИ",
                                ["Директория", "Путь", "Статус"],
                                dirs_data,
                                [20, 80, 20])

    # Статистика
    print_section("СТАТИСТИКА", Color.CYAN)

    existing_dirs = sum(1 for _, path in directories if os.path.exists(path))
    existing_files = sum(1 for _, path in paths_info[:2] if os.path.exists(path))

    stats_data = [
        ["Директории", f"{existing_dirs}/{len(directories)}"],
        ["Плейлисты", f"{existing_files}/2"]
    ]

    # Простая таблица для статистики
    stats_width = STATS_TABLE_WIDTH
    print("┌" + "─" * (stats_width - 2) + "┐")
    print("│" + color_text("СТАТИСТИКА".center(stats_width - 2), Color.CYAN + Color.BOLD) + "│")
    print("├" + "─" * (stats_width - 2) + "┤")
    print(f"│ {color_text('Директории:', Color.WHITE):<20} {existing_dirs}/{len(directories):<16}       │")
    print(f"│ {color_text('Плейлисты:', Color.WHITE):<20} {existing_files}/2{'':<15}       │")
    print("└" + "─" * (stats_width - 2) + "┘")

    if existing_dirs < len(directories):
        print(color_text("\n⚠  Некоторые директории не существуют", Color.YELLOW))
        print(color_text("   Они будут созданы при необходимости", Color.DIM))

    print()
    input(color_text("Нажмите Enter для продолжения... ", Color.DIM))


def show_operation_header(operation_name: str, description: str = "") -> None:
    """Показывает заголовок для операции."""
    print_header()
    print(color_text("=" * PROGRAM_HEADER_WIDTH, Color.BRIGHT_CYAN + Color.BOLD))
    print(color_text(f"  ОПЕРАЦИЯ: {operation_name}", Color.BRIGHT_CYAN + Color.BOLD))

    if description:
        print(color_text(f"  {description}", Color.DIM))

    print(color_text("=" * PROGRAM_HEADER_WIDTH, Color.BRIGHT_CYAN + Color.BOLD))
    print()


def show_operation_result(operation_name: str, result_data: dict) -> None:
    """Показывает результаты операции."""
    print()
    print(color_text("=" * PROGRAM_HEADER_WIDTH, Color.BRIGHT_GREEN + Color.BOLD))
    print(color_text(f"  РЕЗУЛЬТАТЫ: {operation_name}", Color.BRIGHT_GREEN + Color.BOLD))
    print(color_text("=" * PROGRAM_HEADER_WIDTH, Color.BRIGHT_GREEN + Color.BOLD))

    # Статистика
    if 'total' in result_data:
        print(f"\n{color_text('📊 СТАТИСТИКА:', Color.BOLD)}")
        print(f"  Всего файлов: {result_data['total']}")

    if 'success' in result_data:
        success_color = Color.GREEN if result_data['success'] > 0 else Color.YELLOW
        print(f"  Успешно: {color_text(str(result_data['success']), success_color)}")

    if 'failed' in result_data:
        if result_data['failed'] > 0:
            print(f"  Ошибок: {color_text(str(result_data['failed']), Color.RED)}")
        else:
            print(f"  Ошибок: {color_text('0', Color.GREEN)}")

    if 'percentage' in result_data:
        percentage = result_data['percentage']
        if percentage >= 80:
            color = Color.GREEN
        elif percentage >= 50:
            color = Color.YELLOW
        else:
            color = Color.RED
        print(f"  Успешность: {color_text(f'{percentage:.1f}%', color)}")

    # Время выполнения
    if 'time' in result_data:
        print(f"\n{color_text('⏱️  ВРЕМЯ ВЫПОЛНЕНИЯ:', Color.BOLD)}")
        print(f"  {result_data['time']:.2f} секунд")

    # Файлы
    if 'output_file' in result_data:
        print(f"\n{color_text('💾 РЕЗУЛЬТАТ СОХРАНЕН:', Color.BOLD)}")
        output_path = result_data['output_file']
        if len(output_path) > MAX_ITEM_DISPLAY_LENGTH:
            output_path = "..." + output_path[-MAX_ITEM_DISPLAY_TRUNCATED_LENGTH:]
        print(f"  {output_path}")

    if 'report_file' in result_data:
        print(f"{color_text('📄 ОТЧЕТ СОЗДАН:', Color.BOLD)}")
        report_path = result_data['report_file']
        if len(report_path) > MAX_ITEM_DISPLAY_LENGTH:
            report_path = "..." + report_path[-MAX_ITEM_DISPLAY_TRUNCATED_LENGTH:]
        print(f"  {report_path}")

    # Дополнительная информация
    if 'info' in result_data:
        for info_item in result_data['info']:
            print(f"\n{color_text(info_item['title'] + ':', Color.BOLD)}")
            if isinstance(info_item['content'], list):
                for i, item in enumerate(info_item['content'][:MAX_INFO_ITEMS_TO_SHOW], 1):
                    item_display = str(item)
                    if len(item_display) > MAX_ITEM_DISPLAY_LENGTH:
                        item_display = item_display[:MAX_ITEM_DISPLAY_TRUNCATED_LENGTH] + "..."
                    print(f"  {i}. {item_display}")
                if len(info_item['content']) > MAX_INFO_ITEMS_TO_SHOW:
                    print(f"  ... и еще {len(info_item['content']) - MAX_INFO_ITEMS_TO_SHOW} элементов")
            else:
                print(f"  {info_item['content']}")

    print()
    print(color_text("=" * PROGRAM_HEADER_WIDTH, Color.BRIGHT_GREEN + Color.BOLD))


def show_message(message: str, msg_type: str = "info") -> None:
    """Показывает сообщение."""
    if msg_type == "error":
        prefix = color_text("✗ ОШИБКА: ", Color.RED + Color.BOLD)
    elif msg_type == "success":
        prefix = color_text("✓ УСПЕХ: ", Color.GREEN + Color.BOLD)
    elif msg_type == "warning":
        prefix = color_text("⚠ ВНИМАНИЕ: ", Color.YELLOW + Color.BOLD)
    else:
        prefix = color_text("ℹ ИНФО: ", Color.CYAN + Color.BOLD)

    print(f"\n{prefix}{message}")


def show_progress(current: int, total: int, prefix: str = "", suffix: str = "") -> None:
    """Показывает прогресс-бар."""
    bar_length = PROGRESS_BAR_LENGTH
    filled_length = int(bar_length * current // total)
    bar = '█' * filled_length + '░' * (bar_length - filled_length)
    percent = 100 * current / total

    # Очищаем строку
    sys.stdout.write('\r')
    sys.stdout.write(f"{prefix} [{bar}] {percent:.1f}% {suffix}")
    sys.stdout.flush()

    if current == total:
        print()  # Новая строка после завершения


def main() -> None:
    """Основная функция программы."""
    # Создаем дефолтный config.ini если его нет
    if not os.path.exists(config_manager.config_path):
        print_header()
        show_message("Конфигурационный файл не найден!", "warning")
        print("Создаю файл с настройками по умолчанию...")

        try:
            config_manager.create_default_config()
            config_manager.load_config()
            update_paths_from_config()
            show_message("Конфигурационный файл создан успешно!", "success")
            print("\nИспользуйте пункт 0 в меню для редактирования настроек")
            print("Все пути автоматически преобразуются в абсолютные относительно программы")
        except Exception as e:
            show_message(f"Ошибка при создании конфигурации: {e}", "error")

        input(color_text("\nНажмите Enter для продолжения... ", Color.DIM))

    while True:
        try:
            display_menu()
            choice = get_user_choice()

            if choice == 0:
                # Редактирование конфигурации
                show_operation_header("Редактирование конфигурации",
                                      "Изменение настроек программы")
                config_was_updated = config_manager.edit_config_interactively()

                # Обновляем пути после редактирования
                if config_was_updated:
                    if update_paths_from_config():
                        show_message("Настройки успешно обновлены!", "success")
                    else:
                        show_message("Не удалось обновить настройки!", "error")

            elif choice == 1:
                show_operation_header("Анализ сломанных ссылок",
                                      "Проверка работоспособности путей в плейлисте")
                if os.path.exists(get_first_playlist_path()):
                    analyze_playlist(get_first_playlist_path())
                else:
                    show_message(f"Файл не найден: {get_first_playlist_path()}", "error")
                    show_message("Используйте пункт 0 для настройки правильного пути", "warning")

            elif choice == 2:
                show_operation_header("Простая замена путей",
                                      "Замена базового пути для всех файлов")
                if os.path.exists(get_first_playlist_path()):
                    print(f"\nИспользуется путь для замены: {get_new_path()}")
                    replace_path_simple(get_first_playlist_path(), get_new_path())
                else:
                    show_message(f"Файл плейлиста не найден: {get_first_playlist_path()}", "error")

            elif choice == 3:
                show_operation_header("Умная замена путей",
                                      "Поиск файлов по имени в директориях")
                if os.path.exists(get_first_playlist_path()):
                    if os.path.exists(get_directory_path()):
                        replace_path_smart(get_first_playlist_path(), get_directory_path(),
                                           get_not_found_path())
                    else:
                        show_message(f"Директория для поиска не найдена: {get_directory_path()}",
                                     "error")
                        show_message("Используйте пункт 0 для настройки правильного пути",
                                     "warning")
                else:
                    show_message(f"Файл плейлиста не найден: {get_first_playlist_path()}",
                                 "error")

            elif choice == 4:
                show_operation_header("Сравнение плейлистов",
                                      "Поиск различий между двумя XSPF файлами")
                if os.path.exists(get_first_playlist_path()) and os.path.exists(get_second_playlist_path()):
                    checkin_xspf_diff(get_first_playlist_path(), get_second_playlist_path(),
                                      get_xspf_diff_path())
                else:
                    show_message("Один или оба файла плейлистов не найдены:", "error")
                    if not os.path.exists(get_first_playlist_path()):
                        print(f"  • {get_first_playlist_path()}")
                    if not os.path.exists(get_second_playlist_path()):
                        print(f"  • {get_second_playlist_path()}")

            elif choice == 5:
                show_operation_header("Создание плейлиста из различий",
                                      "Создание нового XSPF файла на основе различий")
                create_new_file_with_diff(get_xspf_diff_path(), get_diff_playlist_path())

            elif choice == 6:
                show_operation_header("Обновление настроек",
                                      "Перезагрузка конфигурации из файла")
                if update_paths_from_config():
                    show_message("Настройки успешно обновлены!", "success")
                else:
                    show_message("Не удалось обновить настройки!", "error")
                    show_message("Используйте пункт 0 для редактирования конфигурации.", "warning")
                    show_message("Или проверьте наличие файла config.ini в директории программы.",
                                 "warning")

            elif choice == 7:
                show_operation_header("Просмотр настроек",
                                      "Отображение всех текущих параметров программы")
                show_current_settings()

            elif choice == 8:
                show_operation_header("Завершение работы", "Выход из программы")
                goodbye_msg(get_goodbye_msg())

                print()
                print(color_text(f"Программа завершится через {EXIT_COUNTDOWN_SECONDS} секунды...", Color.YELLOW))
                for i in range(EXIT_COUNTDOWN_SECONDS, 0, -1):
                    print(color_text(f"  {i}...", Color.YELLOW))
                    time.sleep(1)

                sys.exit(0)

            # Добавляем паузу между операциями
            if choice != 7:  # Не добавляем паузу после показа настроек
                print()
                input(color_text("Нажмите Enter для возврата в меню... ", Color.DIM))

        except KeyboardInterrupt:
            print()
            print(color_text("Программа прервана пользователем.", Color.YELLOW))
            sys.exit(0)
        except Exception as e:
            show_message(f"Произошла ошибка: {e}", "error")
            traceback.print_exc()

            print()
            input(color_text("Нажмите Enter для продолжения... ", Color.DIM))


if __name__ == "__main__":
    # Проверяем, поддерживает ли терминал цвета
    try:
        # Для Windows
        if os.name == 'nt':
            kernel32 = ctypes.windll.kernel32
            kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
    except:
        pass

    # Запускаем программу
    try:
        main()
    except KeyboardInterrupt:
        print()
        print(color_text("Программа прервана пользователем.", Color.YELLOW))
        sys.exit(0)
    except Exception as e:
        print(color_text(f"\nКритическая ошибка: {e}", Color.RED + Color.BOLD))
        traceback.print_exc()
        sys.exit(1)
