#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Вспомогательные функции для работы с плейлистами.
"""

import os
import re
from typing import Tuple, List
from dataclasses import dataclass


@dataclass
class PlaylistPath:
    """Структура для хранения пути к файлу в плейлисте."""
    path_to_file: str


def get_filename(path: str) -> str:
    """Получить имя файла с расширением."""
    return os.path.basename(path)


def get_file_path_and_filename_wo_ext(path: str) -> Tuple[str, str]:
    """Получить путь к директории и имя файла без расширения."""
    directory = os.path.dirname(path)
    filename_wo_ext = os.path.splitext(os.path.basename(path))[0]
    return directory, filename_wo_ext


def generate_multiplied_separator_line(separator: str, length: int) -> str:
    """Сгенерировать строку-разделитель заданной длины."""
    return separator * length


def read_playlist(playlist_path: str) -> List[PlaylistPath]:
    """
    Прочитать XSPF плейлист и извлечь пути к файлам.
    Поддерживает как простые XSPF, так и с пространствами имен.
    """
    paths = []

    try:
        with open(playlist_path, 'r', encoding='utf-8') as file:
            content = file.read()

        # Используем регулярные выражения для поиска location тегов
        # Игнорируем пространства имен
        pattern = r'<location[^>]*>(.*?)</location>'
        matches = re.findall(pattern, content, re.IGNORECASE | re.DOTALL)

        for match in matches:
            path = match.strip()
            # Удаляем "file:///" если присутствует
            if path.startswith('file:///'):
                path = path[8:]  # Удаляем "file:///"
            paths.append(PlaylistPath(path_to_file=path))

    except Exception as e:
        print(f"Ошибка при чтении плейлиста {playlist_path}: {e}")

    return paths


def clean_file_path(path: str) -> str:
    """Очистить путь от URL-encoded символов."""
    import html
    import urllib.parse

    # Декодируем HTML entities (&#39; -> ', &amp; -> &)
    cleaned = html.unescape(path)

    # Декодируем ВСЕ URL-encoded символы через urllib.parse.unquote
    cleaned = urllib.parse.unquote(cleaned)

    # Нормализуем слэши для Windows
    cleaned = cleaned.replace('\\', '/')

    return cleaned


def find_file_in_directory(file_name: str, directory_path: str) -> List[str]:
    """
    Найти файл в директории и всех поддиректориях.
    Возвращает список полных путей ко всем найденным файлам.
    """
    found_paths = []

    for root, dirs, files in os.walk(directory_path):
        for file in files:
            if file == file_name:
                found_paths.append(os.path.join(root, file))

    return found_paths


def write_xspf_header(output_file) -> None:
    """Записать заголовок XSPF файла."""
    output_file.write('<?xml version="1.0" encoding="UTF-8"?>\n')
    output_file.write('<playlist xmlns="https://xspf.org/ns/0/" '
                      'xmlns:vlc="https://www.videolan.org/vlc/playlist/ns/0/" version="1">\n')
    output_file.write('\t<title>Плейлист</title>\n')
    output_file.write('\t<trackList>\n')


def write_xspf_track(output_file, track_id: int, file_path: str) -> None:
    """Записать трек в XSPF файл."""
    output_file.write(f'\t\t<track>\n')
    output_file.write(f'\t\t\t<location>file:///{file_path}</location>\n')
    output_file.write(f'\t\t\t<duration>0</duration>\n')
    output_file.write(f'\t\t\t<extension application="https://www.videolan.org/vlc/playlist/0">\n')
    output_file.write(f'\t\t\t\t<vlc:id>{track_id}</vlc:id>\n')
    output_file.write(f'\t\t\t</extension>\n')
    output_file.write(f'\t\t</track>\n')


def write_xspf_footer(output_file, track_count: int) -> None:
    """Записать завершающую часть XSPF файла."""
    output_file.write('\t</trackList>\n')
    output_file.write('\t<extension application="https://www.videolan.org/vlc/playlist/0">\n')
    for j in range(track_count):
        output_file.write(f'\t\t<vlc:item tid="{j}"/>\n')
    output_file.write('\t</extension>\n')
    output_file.write('</playlist>\n')
