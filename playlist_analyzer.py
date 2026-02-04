#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Основные функции для анализа и редактирования XSPF плейлистов.
"""

import os
import re
import datetime
import urllib.parse
from typing import List, Dict, Tuple
from collections import defaultdict

from config import *
from utils import *


def analyze_playlist(playlist_path: str) -> None:
    """
    Анализ сломанных путей до файла.
    Создает отчет в broken_links.txt.
    """
    playlist_paths = read_playlist(playlist_path)

    if not playlist_paths:
        print(f"Не удалось прочитать пути из плейлиста: {playlist_path}")
        return

    # Находим максимальную и минимальную длину путей
    max_length = max(len(path.path_to_file) for path in playlist_paths)
    min_length = min(len(path.path_to_file) for path in playlist_paths)

    # Дополнительные символы для форматирования
    EXTRA_CHARACTERS = 5
    len_with_eighteen_max = max_length + EXTRA_CHARACTERS
    len_without_eighteen_max = max_length
    len_with_eighteen_min = min_length // 2 + EXTRA_CHARACTERS

    # Генерируем разделители
    separator_equals_max = generate_multiplied_separator_line("=", len_with_eighteen_max)
    separator_equals_min = generate_multiplied_separator_line("=", len_without_eighteen_max)
    separator_hash = generate_multiplied_separator_line("#", len_with_eighteen_min)

    playlist_filename = get_filename(playlist_path)

    # Открываем файл для записи отчета
    with open(SAVED_FILE_PATH, 'w', encoding='utf-8') as output_file:
        # Заголовок отчета
        output_file.write(f"{separator_equals_min}\n\n")
        output_file.write(f"{separator_hash} Сломанные ссылки в файле \"{playlist_filename}\": {separator_hash}\n")

        # Проверяем сломанные ссылки
        broken_links = []
        for link in playlist_paths:
            decoded_path = clean_file_path(link.path_to_file)
            if not os.path.exists(decoded_path):
                broken_links.append(link.path_to_file)
                output_file.write(f"{link.path_to_file}\n")

        output_file.write(f"\n{separator_equals_min}\n\n")
        output_file.write(f"{separator_hash} Рабочие ссылки в файле \"{playlist_filename}\": {separator_hash}\n")

        # Записываем рабочие ссылки
        working_links = []
        for link in playlist_paths:
            decoded_path = clean_file_path(link.path_to_file)
            if os.path.exists(decoded_path):
                working_links.append(link.path_to_file)
                output_file.write(f"{link.path_to_file}\n")

        output_file.write(f"\n{separator_equals_min}\n\n")

    # Вывод в консоль
    print(f"{separator_equals_max}\n")
    print(f"{separator_hash} Сломанные ссылки в файле \"{playlist_filename}\": {separator_hash}")
    for link in broken_links:
        print(f"Сломанная ссылка: {link}")

    print(f"\n{separator_equals_max}\n")
    print(f"{separator_hash} Рабочие ссылки в файле \"{playlist_filename}\": {separator_hash}")
    for link in working_links:
        print(f"Рабочая ссылка: {link}")

    print(f"\n{separator_equals_max}\n")
    print(f"Анализ завершен. Отчет сохранен в: {SAVED_FILE_PATH}")


def replace_path_simple(playlist_path: str, new_path: str) -> None:
    """
    Простая замена путей до файла.
    Создает новый плейлист с суффиксом _siedited.xspf.
    """
    directory, filename_wo_ext = get_file_path_and_filename_wo_ext(playlist_path)
    output_filename = f"{filename_wo_ext}_siedited.xspf"

    # Определяем корень проекта
    # current_file_dir = os.path.dirname(os.path.abspath(__file__))
    # playlists_edited_dir = os.path.join(current_file_dir, "playlists_edited")
    from config_manager import config_manager
    playlists_edited_dir = os.path.join(config_manager.exe_dir, "playlists_edited")

    # Создаем путь для сохранения и для вывода
    output_path = os.path.join(playlists_edited_dir, output_filename)

    # Создаем директорию если её нет
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    try:
        with open(playlist_path, 'r', encoding='utf-8') as input_file:
            content = input_file.read()

        # Регулярное выражение для поиска и замены путей
        def replace_location(match):
            full_path = match.group(1)
            # Находим последний слэш
            if '/' in full_path:
                filename = full_path.split('/')[-1]

                # URL-кодируем new_path и filename
                # Нормализуем new_path (заменяем \ на /)
                normalized_new_path = new_path.replace('\\', '/')
                # URL-кодируем обе части отдельно
                encoded_path = urllib.parse.quote(normalized_new_path, safe='/:')

                # Собираем полный путь
                full_url = f"{encoded_path}/{filename}"

                return f'<location>file:///{full_url}</location>'
            return match.group(0)

        # Заменяем все location теги
        pattern = r'<location[^>]*>(.*?)</location>'
        new_content = re.sub(pattern, replace_location, content, flags=re.IGNORECASE | re.DOTALL)

        # Сохраняем новый файл
        with open(output_path, 'w', encoding='utf-8') as output_file:
            output_file.write(new_content)

        print(f"Простая замена ссылок завершена.")
        print(f"Новый плейлист: {output_path}")
        print(f"Новый путь: {new_path}")

    except Exception as e:
        print(f"Ошибка при простой замене путей: {e}")


def replace_path_smart(playlist_path: str, directory_path: str, not_found_path: str) -> None:
    """
    Умная замена путей до файла.
    Ищет файлы по имени в указанной директории и поддиректориях.
    """
    directory, filename_wo_ext = get_file_path_and_filename_wo_ext(playlist_path)
    output_filename = f"{filename_wo_ext}_smedited.xspf"

    # Определяем корень проекта
    # current_file_dir = os.path.dirname(os.path.abspath(__file__))
    # playlists_edited_dir = os.path.join(current_file_dir, "playlists_edited")
    from config_manager import config_manager
    playlists_edited_dir = os.path.join(config_manager.exe_dir, "playlists_edited")

    # Создаем путь для сохранения
    output_path = os.path.join(playlists_edited_dir, output_filename)

    # Создаем директорию если её нет
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    try:
        # Читаем исходный плейлист
        with open(playlist_path, 'r', encoding='utf-8') as file:
            content = file.read()

        # Словари для хранения информации
        found_files = defaultdict(list)  # файл -> список путей
        not_found_files = []

        # Функция для замены location
        def replace_location_smart(match):
            location_tag = match.group(0)
            file_path = match.group(1)

            # Извлекаем имя файла
            if '/' in file_path:
                file_name = file_path.split('/')[-1]
            else:
                file_name = file_path

            # Очищаем имя файла от URL-encoding
            file_name = clean_file_path(file_name)

            # Ищем файл в директории
            found_paths = find_file_in_directory(file_name, directory_path)

            if found_paths:
                # Добавляем в список найденных
                found_files[file_name].extend(found_paths)

                # Берем первый найденный путь
                new_path = found_paths[0]
                # Заменяем обратные слэши на прямые
                new_path = new_path.replace('\\', '/')
                # Добавляем вместо пробелов %20
                new_path = urllib.parse.quote(new_path, safe='/:')
                return f'<location>file:///{new_path}</location>'
            else:
                # Файл не найден
                not_found_files.append(f"{directory_path}/{file_name}")
                return location_tag  # Оставляем оригинальный путь

        # Заменяем все location теги
        pattern = r'<location[^>]*>(.*?)</location>'
        new_content = re.sub(pattern, replace_location_smart, content,
                             flags=re.IGNORECASE | re.DOTALL)

        # Сохраняем новый плейлист
        with open(output_path, 'w', encoding='utf-8') as output_file:
            output_file.write(new_content)

        # Записываем отчет о ненайденных файлах
        with open(not_found_path, 'w', encoding='utf-8') as nf_file:
            if not_found_files:
                nf_file.write("Отсутствующие файлы:\n\n")
                for nf_file_path in not_found_files:
                    nf_file.write(f"{nf_file_path}\n")
            else:
                nf_file.write("Отсутствующих файлов не найдено!\n")

            # Записываем информацию о дубликатах
            has_duplicates = False
            for file_name, paths in found_files.items():
                if len(paths) > 1:
                    if not has_duplicates:
                        nf_file.write("\n")
                        nf_file.write("Найдены дубликаты файлов:\n")
                        has_duplicates = True

                    nf_file.write(f"\nФайл \"{file_name}\" найден в:\n")
                    for path in paths:
                        nf_file.write(f"  {path}\n")

            if not has_duplicates:
                nf_file.write("\nДублирующихся файлов не найдено!\n")

        print(f"Умная замена ссылок завершена.")
        print(f"Новый плейлист: {output_path}")
        print(f"Количество не найденных файлов: {len(not_found_files)}")
        print(f"Отчет о ненайденных файлах: {not_found_path}")

    except Exception as e:
        print(f"Ошибка при умной замене путей: {e}")


def checkin_xspf_diff(playlist_path1: str, playlist_path2: str, diff_output_path: str) -> None:
    """
    Проверка двух XSPF файлов на различия.
    Создает diff файл в формате .txt для create_new_file_with_diff.
    """
    playlist1 = read_playlist(playlist_path1)
    playlist2 = read_playlist(playlist_path2)

    if not playlist1 or not playlist2:
        print("[X] Ошибка при чтении плейлистов.")
        return

    # Получаем пути в виде строк
    paths1 = [p.path_to_file for p in playlist1]
    paths2 = [p.path_to_file for p in playlist2]

    # Находим различия
    diff1 = [p for p in paths2 if p not in paths1]  # То, что есть во втором, но нет в первом
    diff2 = [p for p in paths1 if p not in paths2]  # То, что есть в первом, но нет во втором

    # Записываем ВСЕ различия в один список с префиксом
    all_diffs = []
    if diff1:
        all_diffs.extend(diff1)  # Файлы из второго плейлиста
    if diff2:
        all_diffs.extend(diff2)  # Файлы из первого плейлиста

    with open(diff_output_path, 'w', encoding='utf-8') as diff_file:
        playlist1_filename = get_filename(playlist_path1)
        playlist2_filename = get_filename(playlist_path2)

        diff_file.write(f"Разница между {playlist1_filename} и {playlist2_filename}:\n\n")

        if not all_diffs:
            diff_file.write("Плейлисты идентичны.\n")
        else:
            # Записываем ВСЕ различия подряд с file:///
            for i, path in enumerate(all_diffs, 1):
                diff_file.write(f"{i}. file:///{path}\n")

            # Дополнительная информация
            diff_file.write(f"\n--- Статистика ---\n")
            diff_file.write(f"Всего различий: {len(all_diffs)}\n")
            diff_file.write(f"Уникальных в {playlist2_filename}: {len(diff1)}\n")
            diff_file.write(f"Уникальных в {playlist1_filename}: {len(diff2)}\n")

    print(f"[✓] Сравнение завершено.")
    print(f"   Файл с различиями: {diff_output_path}")
    print(f"   Всего различий: {len(all_diffs)}")
    if diff1:
        print(f"   Уникальных в {playlist2_filename}: {len(diff1)}")
    if diff2:
        print(f"   Уникальных в {playlist1_filename}: {len(diff2)}")
    if not all_diffs:
        print(f"   Плейлисты идентичны.")


def create_new_file_with_diff(diff_file_path: str, output_playlist_path: str) -> None:
    """
    Создание нового XSPF файла с файлами из diff файла.
    """
    try:
        # Проверяем существует ли файл
        if not os.path.exists(diff_file_path):
            print(f"[X] Файл не найден: {diff_file_path}")
            print(f"   Сначала выполните пункт 4 (сравнение плейлистов).")
            return

        with open(diff_file_path, 'r', encoding='utf-8') as diff_file:
            content = diff_file.read()

        # Ищем все строки с file:///
        # Регулярное выражение для поиска путей после file:///
        pattern = r'file:///(.+?)(?:\n|$)'
        matches = re.findall(pattern, content)

        # Альтернативно: ищем строки с цифрами и точками
        if not matches:
            # Ищем строки типа "1. /path/to/file" или "23. C:\path"
            pattern2 = r'\d+\.\s+(.+?)(?:\n|$)'
            matches = re.findall(pattern2, content)

        file_paths = []
        for match in matches:
            path = match.strip()
            # Фильтруем не-пути
            if path and not path.startswith(('Разница между', '--- Статистика', 'Уникальных', 'Всего')):
                # Убираем возможные остатки нумерации
                if path[0].isdigit() and '.' in path:
                    # Еще раз убираем "1. " если осталось
                    dot_idx = path.find('.')
                    if dot_idx != -1:
                        path = path[dot_idx + 1:].strip()
                file_paths.append(path)

        if not file_paths:
            print(f"[!]  В файле различий не найдено путей к файлам.")
            print(f"   Проверьте содержимое файла: {diff_file_path}")

            # Покажем что в файле
            with open(diff_file_path, 'r', encoding='utf-8') as f:
                print(f"   Содержимое файла:")
                for i, line in enumerate(f.readlines()[:10], 1):
                    print(f"   {i}: {line.strip()}")

            return

        # Создаем новый XSPF файл
        with open(output_playlist_path, 'w', encoding='utf-8') as xspf_file:
            write_xspf_header(xspf_file)

            for i, file_path in enumerate(file_paths):
                write_xspf_track(xspf_file, i, file_path)

            write_xspf_footer(xspf_file, len(file_paths))

        print(f"[✓] Создание плейлиста из разницы завершено.")
        print(f"   Новый плейлист: {output_playlist_path}")
        print(f"   Добавлено треков: {len(file_paths)}")

    except FileNotFoundError:
        print(f"[X] Файл не найден: {diff_file_path}")
    except Exception as e:
        print(f"[X] Ошибка при создании плейлиста из разницы: {e}")


def goodbye_msg(message: str) -> None:
    """Вывод прощального сообщения с текущей датой и временем."""
    current_time = datetime.datetime.now()
    formatted_time = current_time.strftime("%Y-%m-%d %H:%M:%S")

    print(f"\n{message}")
    print(f"Дата и время: {formatted_time}")
