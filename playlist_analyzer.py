"""
Основные функции для анализа и редактирования XSPF плейлистов.
"""

import os
import re
import time
import shutil
import datetime
import traceback
import urllib.parse
from typing import List, Dict, Tuple, Optional
from collections import defaultdict

from config import *
from utils import *
from config_manager import config_manager

# from utils import Statistics

# Глобальная статистика
stats = Statistics()

# Константы для оформления и поведения в этом модуле
MAX_CONSOLE_WIDTH = 120
DEFAULT_CONSOLE_WIDTH_IF_FAILED = 80
REPORT_HEADER_WIDTH = 80
PROGRESS_BAR_LENGTH = 50
STATS_SEPARATOR_WIDTH = 60
RESULT_SEPARATOR_WIDTH = 60
MAX_NOT_FOUND_FILES_TO_SHOW = 10
ANALYSIS_PROGRESS_UPDATE_INTERVAL = 5  # Каждые N файлов обновлять прогресс
MAX_BROKEN_LINKS_TO_SHOW_FULL = 5
SMART_REPLACE_PROGRESS_UPDATE_INTERVAL = 5  # Может отличаться от анализа
MAX_REPLACEMENT_EXAMPLES = 3
NUMBER_OF_TRACKS_TO_SHOW = 5


def print_progress_bar(iteration: int, total: int, prefix: str = '',
                       suffix: str = '', length: int = PROGRESS_BAR_LENGTH, fill: str = '█'):
    """Печатает прогресс-бар."""
    percent = "{0:.1f}".format(100 * (iteration / float(total)))
    filled_length = int(length * iteration // total)
    bar = fill * filled_length + '-' * (length - filled_length)
    print(f'\r{prefix} |{bar}| {percent}% {suffix}', end='\r' if iteration != total else '\n')


def analyze_playlist(playlist_path: str) -> None:
    """
    Анализ сломанных путей до файла.
    Создает отчет в broken_links.txt.
    """
    # stats = Statistics()

    stats.start_operation("Анализ сломанных ссылок")
    # stats.operation_name = "Анализ сломанных ссылок"
    # stats.start_time = time.time()

    try:
        playlist_paths = read_playlist(playlist_path)
        stats.total_files = len(playlist_paths)

        if not playlist_paths:
            print(f"[X] Не удалось прочитать пути из плейлиста: {playlist_path}")
            stats.end_operation()
            return

        playlist_filename = get_filename(playlist_path)

        print(f"\nАнализируемый плейлист: {playlist_filename}")
        print(f"Всего файлов для проверки: {stats.total_files}")

        # Определяем ширину консоли для форматирования
        try:
            console_width = shutil.get_terminal_size().columns - 10  # Отступы
            console_width = min(console_width, MAX_CONSOLE_WIDTH)  # Максимальная ширина
        except:
            console_width = DEFAULT_CONSOLE_WIDTH_IF_FAILED  # Стандартная ширина по умолчанию

        broken_links = []
        working_links = []

        print("\nПроверка файлов...")

        # Проверяем все пути
        for i, link in enumerate(playlist_paths):
            decoded_path = clean_file_path(link.path_to_file)
            exists = os.path.exists(decoded_path)

            if exists:
                working_links.append(link)
            else:
                broken_links.append(link)

            # Показываем прогресс
            if i % ANALYSIS_PROGRESS_UPDATE_INTERVAL == 0 or i == len(playlist_paths) - 1:
                print_progress_bar(i + 1, len(playlist_paths),
                                   prefix='Проверка ссылок:',
                                   suffix=f'{i + 1}/{len(playlist_paths)}')

        stats.broken_links = len(broken_links)
        stats.working_links = len(working_links)

        # Записываем отчет в файл
        report_path = get_saved_file_path()
        os.makedirs(os.path.dirname(report_path), exist_ok=True)

        with open(report_path, 'w', encoding='utf-8') as output_file:
            # Заголовок отчета
            output_file.write(f"Отчет анализа плейлиста: {playlist_filename}\n")
            output_file.write(f"Дата создания: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            output_file.write(f"Всего файлов: {stats.total_files}\n")
            output_file.write(f"Рабочих ссылок: {stats.working_links}\n")
            output_file.write(f"Сломанных ссылок: {stats.broken_links}\n")
            output_file.write("=" * REPORT_HEADER_WIDTH + "\n\n")

            if broken_links:
                output_file.write(f"СЛОМАННЫЕ ССЫЛКИ ({len(broken_links)}):\n\n")
                for i, link in enumerate(broken_links, 1):
                    # Декодируем путь для читаемости
                    clean_path = clean_file_path(link.path_to_file)
                    output_file.write(f"{i:3d}. {clean_path}\n")

            if working_links:
                output_file.write(f"\n{'=' * REPORT_HEADER_WIDTH}\n\n")
                output_file.write(f"РАБОЧИЕ ССЫЛКИ ({len(working_links)}):\n\n")
                for i, link in enumerate(working_links, 1):
                    clean_path = clean_file_path(link.path_to_file)
                    output_file.write(f"{i:3d}. {clean_path}\n")

        # Вывод результатов в консоль
        print(f"\n{'=' * RESULT_SEPARATOR_WIDTH}")
        print(f"РЕЗУЛЬТАТЫ АНАЛИЗА: {playlist_filename}")
        print(f"{'=' * RESULT_SEPARATOR_WIDTH}")

        # Отображение сломанных ссылок
        if broken_links:
            print(f"\n[!] СЛОМАННЫЕ ССЫЛКИ ({len(broken_links)}):")

            # Определяем, сколько ссылок показывать полностью
            links_to_show = min(len(broken_links), MAX_BROKEN_LINKS_TO_SHOW_FULL)

            for i, link in enumerate(broken_links[:links_to_show], 1):
                # Декодируем путь
                clean_path = clean_file_path(link.path_to_file)

                print(f"\n  {i:2d}. ", end="")

                # Показываем путь, разбивая на строки если нужно
                if len(clean_path) <= console_width - 6:  # 6 символов на номер и отступ
                    print(clean_path)
                else:
                    # Разбиваем путь на директорию и файл
                    dir_part = os.path.dirname(clean_path)
                    file_part = os.path.basename(clean_path)

                    if dir_part:
                        print(f"{dir_part}/")
                        print(f"     {file_part}")
                    else:
                        print(clean_path)

            # Если есть еще ссылки, показываем их свернуто
            if len(broken_links) > links_to_show:
                print(f"\n  ... и еще {len(broken_links) - links_to_show} ссылок")

                # Показываем первые несколько символов остальных ссылок
                for i in range(links_to_show, min(links_to_show + 3, len(broken_links))):
                    clean_path = clean_file_path(broken_links[i].path_to_file)
                    filename = os.path.basename(clean_path)
                    print(f"  {i + 1:2d}. .../{filename}")

                if len(broken_links) > links_to_show + 3:
                    print(f"  ...")
        else:
            print(f"\n[✓] СЛОМАННЫХ ССЫЛОК НЕ НАЙДЕНО")

        # Статистика
        # print(f"\nСТАТИСТИКА:")
        # print(f"   Всего файлов в плейлисте: {stats.total_files}")
        #
        # if stats.total_files > 0:
        #     broken_percentage = (stats.broken_links / stats.total_files) * 100
        #     working_percentage = (stats.working_links / stats.total_files) * 100
        #
        #     # Текстовая индикация вместо эмодзи
        #     if broken_percentage == 0:
        #         broken_status = "[✓]"
        #     elif broken_percentage < 20:
        #         broken_status = "[!]"
        #     else:
        #         broken_status = "[X]"
        #
        #     print(f"   {broken_status} Сломанные ссылки: {stats.broken_links} ({broken_percentage:.1f}%)")
        #     print(f"   [✓] Рабочих ссылок: {stats.working_links} ({working_percentage:.1f}%)")

        # Информация о файле отчета
        print(f"\nОтчет сохранен:")
        report_size = os.path.getsize(report_path) if os.path.exists(report_path) else 0
        print(f"   Файл: {report_path}")
        print(f"   Размер: {report_size:,} байт")

        # Совет по исправлению
        if broken_links:
            print(f"\nРЕКОМЕНДАЦИИ:")
            print(f"   1. Проверьте существование указанных файлов")
            print(f"   2. Используйте 'Умную замену путей' (пункт 3 в меню)")
            print(f"   3. Проверьте права доступа к файлам")

        print(f"\n{'=' * RESULT_SEPARATOR_WIDTH}")

        # # Время выполнения
        # stats.end_time = time.time()
        # duration = stats.end_time - stats.start_time
        # print(f"\nВремя выполнения: {duration:.2f} секунд")
        # print(f"{'=' * RESULT_SEPARATOR_WIDTH}")
        stats.end_operation()

    except FileNotFoundError as e:
        print(f"[X] Файл не найден: {e}")
        stats.end_operation()
    except PermissionError as e:
        print(f"[X] Ошибка доступа: {e}")
        stats.end_operation()
    except Exception as e:
        print(f"[X] Ошибка при анализе плейлиста: {e}")
        traceback.print_exc()
        stats.end_operation()


def replace_path_simple(playlist_path: str, new_path: str) -> None:
    """
    Простая замена путей до файла.
    Создает новый плейлист с суффиксом _siedited.xspf.
    """

    stats.start_operation("Простая замена путей")

    try:
        # Проверяем существование исходного файла
        if not os.path.exists(playlist_path):
            print(f"[X] Файл не найден: {playlist_path}")
            return

        directory, filename_wo_ext = get_file_path_and_filename_wo_ext(playlist_path)
        output_filename = f"{filename_wo_ext}_siedited.xspf"

        playlists_edited_dir = get_playlists_edited_dir()
        # os.path.join автоматически использует правильный разделитель для ОС
        output_path = os.path.join(playlists_edited_dir, output_filename)

        # Создаем директорию если её нет
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        display_output_path = output_path.replace(os.sep, '/')

        print(f"\nИсходный плейлист: {playlist_path}")
        print(f"Новый путь: {new_path}")
        print(f"Выходной файл: {display_output_path}")

        # Читаем исходный файл
        with open(playlist_path, 'r', encoding='utf-8') as input_file:
            content = input_file.read()

        # Подсчет треков
        track_pattern = r'<track>'
        tracks = re.findall(track_pattern, content, re.IGNORECASE)
        total_tracks = len(tracks)

        if total_tracks == 0:
            print("[!] В плейлисте не найдено треков")
            return

        print(f"\nВсего треков для обработки: {total_tracks}")

        # Нормализуем и убираем лишние слэши в конце один раз
        normalized_new_path = new_path.replace('\\', '/').rstrip('/')
        # URL-кодируем путь один раз
        encoded_base_path = urllib.parse.quote(normalized_new_path, safe='/:')

        def replace_location(match):
            full_path_raw = match.group(1)

            # Удаляем file:/// если есть
            if full_path_raw.startswith('file:///'):
                full_path_raw = full_path_raw[8:]

            # Обрабатывает / и \
            filename_raw = os.path.basename(full_path_raw)

            # Собираем полный URL для нового <location>
            full_url = f"{encoded_base_path}/{filename_raw}"
            # Возвращаем обновленный тег <location>
            return f'<location>file:///{full_url}</location>'

        pattern = r'<location[^>]*>(.*?)</location>'

        # Находим все совпадения для подсчета прогресса
        matches = list(re.finditer(pattern, content, re.IGNORECASE | re.DOTALL))

        print("\nЗамена путей...")

        # Обрабатываем с прогрессом
        result_parts = []
        last_pos = 0

        for i, match in enumerate(matches):
            result_parts.append(content[last_pos:match.start()])
            result_parts.append(replace_location(match))
            last_pos = match.end()

            # Обновляем прогресс каждые 5 треков
            if i % ANALYSIS_PROGRESS_UPDATE_INTERVAL == 0 or i == len(matches) - 1:
                print_progress_bar(i + 1, len(matches),
                                   prefix='Обработка:',
                                   suffix=f'{i + 1}/{len(matches)}')

        result_parts.append(content[last_pos:])
        new_content = ''.join(result_parts)

        # Сохраняем новый файл
        with open(output_path, 'w', encoding='utf-8') as output_file:
            output_file.write(new_content)

        stats.total_files = len(matches)
        stats.working_links = len(matches)

        # Проверяем, что файл создан
        if os.path.exists(output_path):
            file_size = os.path.getsize(output_path)

            def print_replacement_examples(matches_list, base_path_decoded, base_path_encoded):
                if not matches_list:
                    print(f"\n[!] Нет треков для отображения примеров.")
                    return

                print(f"{'=' * STATS_SEPARATOR_WIDTH}")
                print(f"\nЗАМЕНЕННЫЕ ПУТИ:")
                print(f"{'=' * STATS_SEPARATOR_WIDTH}")

                # Находим несколько примеров
                sample_matches = matches_list[:min(MAX_REPLACEMENT_EXAMPLES, len(matches_list))]

                for i, match in enumerate(sample_matches, 1):
                    old_path_raw = match.group(1)  # Сырой путь из плейлиста

                    # Удаляем file:/// если есть
                    if old_path_raw.startswith('file:///'):
                        old_path_raw_no_proto = old_path_raw[8:]
                    else:
                        old_path_raw_no_proto = old_path_raw

                    # Декодируем старый путь для читаемости
                    old_path_decoded = clean_file_path(old_path_raw_no_proto)
                    filename_raw = os.path.basename(old_path_raw_no_proto)

                    # Декодируем имя файла
                    filename_decoded = clean_file_path(filename_raw)

                    # Формируем новые пути для отображения
                    new_full_path_decoded = f"{base_path_decoded}/{filename_decoded}"
                    new_full_path_encoded = f"file:///{base_path_encoded}/{filename_raw}"

                    print(f"\n  {i}. {filename_decoded}")

                    # Старый путь
                    print(f"     Старый путь: {old_path_decoded}")
                    # print(f"       {old_path_decoded}")

                    # Новый путь в плейлисте
                    print(f"     Новый путь (в плейлисте): {new_full_path_encoded}")
                    # print(f"       {new_full_path_encoded}")

                    print(f"     Новый путь (декодированный): {new_full_path_decoded}")
                    # print(f"       {new_full_path_decoded}")

            # Вывод результатов
            print(f"\n{'=' * RESULT_SEPARATOR_WIDTH}")
            print(f"РЕЗУЛЬТАТЫ:")
            print(f"{'=' * RESULT_SEPARATOR_WIDTH}")

            print(f"\n[✓] ЗАМЕНА ВЫПОЛНЕНА УСПЕШНО")
            print(f"\nОбработано треков: {len(matches)}")
            print(f"Новый плейлист: {display_output_path}")
            print(f"Размер файла: {file_size:,} байт")

            # Примеры замененных путей (первые 3)
            print_replacement_examples(
                matches,
                normalized_new_path,  # base_path_decoded
                encoded_base_path  # base_path_encoded
            )

            # Информация о кодировании
            print(f"\nИНФОРМАЦИЯ:")
            print(f"  • Старые пути: отображаются без file:///")
            print(f"  • Новые пути в плейлисте: сохраняются с file:/// и URL-encoding")
            print(f"  • Новые пути для просмотра: показываются декодированными")

            # duration = time.time() - stats.start_time
            # print(f"\nВремя выполнения: {duration:.2f} сек.")
            # print(f"{'=' * RESULT_SEPARATOR_WIDTH}")

        else:
            print(f"\n[X] ОШИБКА: Файл не был создан: {display_output_path}")  # Используем отформатированный путь
            stats.end_operation()
            return

        stats.end_operation()

    except FileNotFoundError as e:
        print(f"[X] Файл не найден: {e}")
        stats.end_operation()
    except PermissionError as e:
        print(f"[X] Ошибка доступа: {e}")
        print(f"   Убедитесь, что у вас есть права на запись.")
        stats.end_operation()
    except Exception as e:
        print(f"[X] Ошибка при замене путей: {e}")
        traceback.print_exc()
        stats.end_operation()


def replace_path_smart(playlist_path: str, directory_path: str, not_found_path: str) -> None:
    """
    Умная замена путей до файла.
    Ищет файлы по имени в указанной директории и поддиректориях.
    """
    # stats = Statistics()

    # Инициализируем время вручную
    # stats.operation_name = "Умная замена путей"
    # stats.start_time = time.time()
    stats.start_operation("Умная замена путей")

    try:
        directory, filename_wo_ext = get_file_path_and_filename_wo_ext(playlist_path)
        output_filename = f"{filename_wo_ext}_smedited.xspf"

        playlists_edited_dir = get_playlists_edited_dir()
        output_path = os.path.join(playlists_edited_dir, output_filename)

        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        with open(playlist_path, 'r', encoding='utf-8') as file:
            content = file.read()

        # Подсчет треков
        track_pattern = r'<track>'
        tracks = re.findall(track_pattern, content, re.IGNORECASE)
        stats.total_files = len(tracks)

        found_files = defaultdict(list)
        not_found_files = []
        duplicates_count = 0

        print(f"\nИспользуется папка для поиска: {directory_path}")
        print(f"Всего треков для обработки: {stats.total_files}")

        def replace_location_smart(match):
            nonlocal duplicates_count, found_files, not_found_files
            location_tag = match.group(0)
            file_path = match.group(1)

            if '/' in file_path:
                file_name = file_path.split('/')[-1]
            else:
                file_name = file_path

            file_name = clean_file_path(file_name)
            found_paths = find_file_in_directory(file_name, directory_path)

            if found_paths:
                found_files[file_name].extend(found_paths)
                if len(found_paths) > 1:
                    duplicates_count += 1

                new_path = found_paths[0].replace('\\', '/')
                new_path = urllib.parse.quote(new_path, safe='/:')
                stats.found_files += 1
                return f'<location>file:///{new_path}</location>'
            else:
                not_found_files.append(f"{directory_path}/{file_name}")
                stats.not_found_files += 1
                return location_tag

        pattern = r'<location[^>]*>(.*?)</location>'

        # Обрабатываем по одному для отображения прогресса
        matches = list(re.finditer(pattern, content, re.IGNORECASE | re.DOTALL))

        result_parts = []
        last_pos = 0

        # Показываем прогресс только один раз
        if len(matches) > 0:
            for i, match in enumerate(matches):
                result_parts.append(content[last_pos:match.start()])
                result_parts.append(replace_location_smart(match))
                last_pos = match.end()

                if i % SMART_REPLACE_PROGRESS_UPDATE_INTERVAL == 0 or i == len(matches) - 1:
                    print_progress_bar(i + 1, len(matches),
                                       prefix='Поиск файлов:',
                                       suffix=f'{i + 1}/{len(matches)}')

        result_parts.append(content[last_pos:])
        new_content = ''.join(result_parts)

        with open(output_path, 'w', encoding='utf-8') as output_file:
            output_file.write(new_content)

        # Отчет о ненайденных файлах
        with open(not_found_path, 'w', encoding='utf-8') as nf_file:
            if not_found_files:
                nf_file.write(f"Отсутствующие файлы: {len(not_found_files)}\n\n")
                for nf_file_path in not_found_files:
                    nf_file.write(f"{nf_file_path}\n")
            else:
                nf_file.write("Отсутствующих файлов не найдено!\n")

            if duplicates_count > 0:
                nf_file.write(f"\nНайдено дубликатов: {duplicates_count}\n")
                for file_name, paths in found_files.items():
                    if len(paths) > 1:
                        nf_file.write(f"\nФайл \"{file_name}\" найден в:\n")
                        for path in paths:
                            nf_file.write(f"  {path}\n")

        # Улучшенный вывод результатов
        print(f"\n{'=' * RESULT_SEPARATOR_WIDTH}")
        print(f"РЕЗУЛЬТАТЫ УМНОЙ ЗАМЕНЫ")
        print(f"{'=' * RESULT_SEPARATOR_WIDTH}")

        # print(f"\n📊 СТАТИСТИКА:")
        # print(f"   • Всего треков: {stats.total_files}")
        #
        # # Добавляем проверку деления на ноль
        # if stats.total_files > 0:
        #     found_percentage = (stats.found_files / stats.total_files) * 100
        #     not_found_percentage = (stats.not_found_files / stats.total_files) * 100
        # else:
        #     found_percentage = 0
        #     not_found_percentage = 0
        #
        # print(f"   • Найдено файлов: {stats.found_files} ({found_percentage:.1f}%)")
        # print(f"   • Не найдено: {stats.not_found_files} ({not_found_percentage:.1f}%)")
        # print(f"   • Дубликатов: {duplicates_count}")

        if not_found_files:
            print(f"\n⚠  НЕНАЙДЕННЫЕ ФАЙЛЫ ({len(not_found_files)}):")
            for i, nf in enumerate(not_found_files[:MAX_NOT_FOUND_FILES_TO_SHOW], 1):
                # Извлекаем только имя файла для красоты
                filename = os.path.basename(nf)
                # Декодируем URL-encoded символы если есть
                try:
                    filename = urllib.parse.unquote(filename)
                except:
                    pass
                print(f"  {i}. {filename}")
            if len(not_found_files) > MAX_NOT_FOUND_FILES_TO_SHOW:
                print(f"  ... и еще {len(not_found_files) - MAX_NOT_FOUND_FILES_TO_SHOW} файлов")

        print(f"\n💾 Результаты сохранены:")
        print(f"   • Новый плейлист: {output_path}")
        print(f"   • Отчет: {not_found_path}")
        print(f"{'=' * RESULT_SEPARATOR_WIDTH}")

        stats.duplicates_found = duplicates_count

        # # Завершаем операцию вручную
        # stats.end_time = time.time()
        # duration = stats.end_time - stats.start_time
        #
        # print(f"\n{'=' * STATS_SEPARATOR_WIDTH}")
        # print(f"Итоговая статистика:")
        # print(f"{'=' * STATS_SEPARATOR_WIDTH}")
        # print(f"Время выполнения: {duration:.2f} сек.")
        # print(f"Обработано файлов: {len(matches)}")
        # print(f"{'=' * STATS_SEPARATOR_WIDTH}")
        stats.end_operation()

    except FileNotFoundError as e:
        print(f"[X] Файл не найден: {e}")
        stats.end_operation()
    except PermissionError as e:
        print(f"[X] Ошибка доступа: {e}")
        print(f"   Убедитесь, что у вас есть права на чтение/запись.")
        stats.end_operation()
    except Exception as e:
        print(f"[X] Ошибка при умной замене путей: {e}")
        # import traceback
        traceback.print_exc()
        stats.end_operation()


def checkin_xspf_diff(playlist_path1: str, playlist_path2: str, diff_output_path: str) -> None:
    """
    Проверка двух XSPF файлов на различия.
    """
    # global stats
    # stats = Statistics()

    stats.start_operation("Сравнение плейлистов")
    # stats.operation_name = "Сравнение плейлистов"
    # stats.start_time = time.time()

    try:
        playlist1 = read_playlist(playlist_path1)
        playlist2 = read_playlist(playlist_path2)

        if not playlist1 or not playlist2:
            print("[X] Ошибка при чтении плейлистов.")
            stats.end_operation()
            return

        stats.total_files = len(playlist1) + len(playlist2)

        paths1 = [p.path_to_file for p in playlist1]
        paths2 = [p.path_to_file for p in playlist2]

        diff1 = [p for p in paths2 if p not in paths1]  # Уникальные во втором
        diff2 = [p for p in paths1 if p not in paths2]  # Уникальные в первом

        all_diffs = diff1 + diff2
        stats.differences_found = len(all_diffs)

        # Создаем директорию если её нет
        os.makedirs(os.path.dirname(diff_output_path), exist_ok=True)

        with open(diff_output_path, 'w', encoding='utf-8') as diff_file:
            playlist1_filename = get_filename(playlist_path1)
            playlist2_filename = get_filename(playlist_path2)

            diff_file.write(f"Разница между {playlist1_filename} и {playlist2_filename}:\n\n")

            if not all_diffs:
                diff_file.write("Плейлисты идентичны.\n")
            else:
                for i, path in enumerate(all_diffs, 1):
                    diff_file.write(f"{i}. file:///{path}\n")

                diff_file.write(f"\n--- Статистика ---\n")
                diff_file.write(f"Всего различий: {len(all_diffs)}\n")
                diff_file.write(f"Уникальных в {playlist2_filename}: {len(diff1)}\n")
                diff_file.write(f"Уникальных в {playlist1_filename}: {len(diff2)}\n")
                diff_file.write(f"Общие треки: {len(set(paths1) & set(paths2))}\n")

        # Улучшенный вывод
        print(f"\n{'=' * RESULT_SEPARATOR_WIDTH}")
        print(f"РЕЗУЛЬТАТЫ СРАВНЕНИЯ")
        print(f"{'=' * RESULT_SEPARATOR_WIDTH}")

        print(f"\nФайлы:")
        print(f"   • {playlist1_filename}: {len(playlist1)} треков")
        print(f"   • {playlist2_filename}: {len(playlist2)} треков")

        common = len(set(paths1) & set(paths2))
        print(f"\nСтатистика по плейлистам:")
        print(f"   • Общие треки: {common}")
        print(f"   • Уникальные в {playlist1_filename}: {len(diff2)}")
        print(f"   • Уникальные в {playlist2_filename}: {len(diff1)}")
        print(f"   • Всего различий: {len(all_diffs)}")

        if len(diff2) > 0:
            print(f"\nУникальные в {playlist1_filename}:")
            for i, path in enumerate(diff2[:5], 1):  # Показываем первые 5
                # Декодируем имя файла
                decoded_path = clean_file_path(path)
                filename = os.path.basename(decoded_path)
                print(f"   {i}. {filename}")
            if len(diff2) > 5:
                print(f"   ... и еще {len(diff2) - 5} треков")

        if len(diff1) > 0:
            print(f"\nУникальные в {playlist2_filename}:")
            for i, path in enumerate(diff1[:5], 1):  # Показываем первые 5
                decoded_path = clean_file_path(path)
                filename = os.path.basename(decoded_path)
                print(f"   {i}. {filename}")
            if len(diff1) > 5:
                print(f"   ... и еще {len(diff1) - 5} треков")

        print(f"\nОтчет сохранен в: {diff_output_path}")
        print(f"{'=' * RESULT_SEPARATOR_WIDTH}")

        # Время выполнения
        # stats.end_time = time.time()
        # duration = stats.end_time - stats.start_time
        # print(f"\nВремя выполнения: {duration:.2f} сек.")
        # print(f"{'=' * RESULT_SEPARATOR_WIDTH}")
        stats.end_operation()

    except FileNotFoundError as e:
        print(f"[X] Файл не найден: {e}")
        stats.end_operation()
    except PermissionError as e:
        print(f"[X] Ошибка доступа: {e}")
        stats.end_operation()
    except Exception as e:
        print(f"[X] Ошибка: {e}")
        # import traceback
        traceback.print_exc()
        stats.end_operation()


def create_new_file_with_diff(diff_file_path: str, output_playlist_path: str) -> None:
    """
    Создание нового XSPF файла с файлами из diff файла.
    """
    # global stats
    # stats = Statistics()
    # stats.operation_name = "Создание плейлиста из различий"
    # stats.start_time = time.time()
    stats.start_operation("Создание плейлиста из различий")

    try:
        if not os.path.exists(diff_file_path):
            print(f"[X] Файл не найден: {diff_file_path}")
            print(f"   Сначала выполните пункт 4 (сравнение плейлистов).")
            stats.end_operation()
            # if stats.start_time:
            #     # Вывод статистики при ошибке (опционально)
            #     duration = time.time() - stats.start_time
            #     print(f"{'=' * STATS_SEPARATOR_WIDTH}")
            #     print(f"СТАТИСТИКА ОПЕРАЦИИ: {stats.operation_name} (ЗАВЕРШЕНО С ОШИБКОЙ)")
            #     print(f"Время выполнения: {duration:.2f} сек.")
            #     print(f"{'=' * STATS_SEPARATOR_WIDTH}")
            return

        with open(diff_file_path, 'r', encoding='utf-8') as diff_file:
            content = diff_file.read()

        pattern = r'file:///(.+?)(?:\n|$)'
        matches = re.findall(pattern, content)

        if not matches:
            pattern2 = r'\d+\.\s+(.+?)(?:\n|$)'
            matches = re.findall(pattern2, content)

        file_paths = []
        for match in matches:
            path = match.strip()
            if path and not path.startswith(('Разница между', '--- Статистика', 'Уникальных', 'Всего')):
                if path[0].isdigit() and '.' in path:
                    dot_idx = path.find('.')
                    if dot_idx != -1:
                        path = path[dot_idx + 1:].strip()
                file_paths.append(path)

        stats.total_files = len(file_paths)

        if not file_paths:
            print(f"[!]  В файле различий не найдено путей к файлам.")

            # Покажем что в файле для отладки
            print(f"\nСодержимое файла различий (первые 10 строк):")
            with open(diff_file_path, 'r', encoding='utf-8') as f:
                for i, line in enumerate(f.readlines()[:MAX_NOT_FOUND_FILES_TO_SHOW], 1):
                    print(f"   {i}: {line.strip()}")

            if stats.start_time:  # Убедимся, что время начала было установлено
                duration = time.time() - stats.start_time
                print(f"{'=' * STATS_SEPARATOR_WIDTH}")
                print(f"СТАТИСТИКА ОПЕРАЦИИ: {stats.operation_name}")
                print(f"Всего файлов: {stats.total_files}")
                print(f"Время выполнения: {duration:.2f} сек.")
                print(f"{'=' * STATS_SEPARATOR_WIDTH}")
            return

        # Создаем новый XSPF с прогрессом
        print(f"Создание плейлиста из {len(file_paths)} треков...")

        with open(output_playlist_path, 'w', encoding='utf-8') as xspf_file:
            write_xspf_header(xspf_file)

            for i, file_path in enumerate(file_paths):
                write_xspf_track(xspf_file, i, file_path)

                if i % 10 == 0 or i == len(file_paths) - 1:
                    print_progress_bar(i + 1, len(file_paths),
                                       prefix='Создание плейлиста:',
                                       suffix=f'{i + 1}/{len(file_paths)}')

            write_xspf_footer(xspf_file, len(file_paths))

        # Проверяем, что файл создан
        if os.path.exists(output_playlist_path):
            file_size = os.path.getsize(output_playlist_path)

            print(f"\n{'=' * RESULT_SEPARATOR_WIDTH}")
            print(f"✅ ПЛЕЙЛИСТ УСПЕШНО СОЗДАН")
            print(f"{'=' * RESULT_SEPARATOR_WIDTH}")

            print(f"\n📊 СТАТИСТИКА:")
            print(f"   • Создано треков: {len(file_paths)}")
            print(f"   • Размер файла: {file_size:,} байт")
            print(f"   • Путь к файлу: {output_playlist_path}")

            # Показываем первые несколько треков
            if len(file_paths) > 0:
                print(f"\n📋 ПЕРВЫЕ ТРЕКИ:")
                for i, path in enumerate(file_paths[:NUMBER_OF_TRACKS_TO_SHOW], 1):
                    # Извлекаем имя файла
                    if '/' in path:
                        filename = path.split('/')[-1]
                    elif '\\' in path:
                        filename = path.split('\\')[-1]
                    else:
                        filename = path

                    # Декодируем URL-encoded символы
                    try:
                        filename = urllib.parse.unquote(filename)
                    except:
                        pass

                    print(f"   {i}. {filename}")

                if len(file_paths) > NUMBER_OF_TRACKS_TO_SHOW:
                    print(f"   ... и еще {len(file_paths) - NUMBER_OF_TRACKS_TO_SHOW} треков")

            print(f"\n{'=' * RESULT_SEPARATOR_WIDTH}")
        else:
            print(f"\n[X] ОШИБКА: Файл не был создан: {output_playlist_path}")

    except FileNotFoundError as e:
        print(f"[X] Файл не найден: {e}")
    except PermissionError as e:
        print(f"[X] Ошибка доступа: {e}")
        print(f"   Убедитесь, что у вас есть права на запись в директорию.")
    except Exception as e:
        print(f"[X] Ошибка при создании плейлиста из разницы: {e}")
        # import traceback
        traceback.print_exc()
    finally:
        # Всегда завершаем операцию
        stats.end_operation()
        # if stats.start_time:  # Убедимся, что время начала было установлено
        #     duration = time.time() - stats.start_time
        #     print(f"{'=' * STATS_SEPARATOR_WIDTH}")
        #     print(f"СТАТИСТИКА ОПЕРАЦИИ: {stats.operation_name}")
        #     print(f"Всего файлов: {stats.total_files}")
        #     print(f"Время выполнения: {duration:.2f} сек.")
        #     print(f"{'=' * STATS_SEPARATOR_WIDTH}")


def goodbye_msg(message: str) -> None:
    """Вывод прощального сообщения с текущей датой и временем."""
    current_time = datetime.datetime.now()
    formatted_time = current_time.strftime("%Y-%m-%d %H:%M:%S")

    print(f"\n{'=' * RESULT_SEPARATOR_WIDTH}")
    print(f"ЗАВЕРШЕНИЕ РАБОТЫ")
    print(f"{'=' * RESULT_SEPARATOR_WIDTH}")
    print(f"\n{message}")
    print(f"Дата и время: {formatted_time}")
    print(f"{'=' * RESULT_SEPARATOR_WIDTH}")
