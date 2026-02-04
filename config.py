#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Конфигурационный модуль для работы с XSPF плейлистами.
Использует config.ini файл для хранения настроек.

Пример использования config.ini:
[PATHS]
new_path = C:/Users/Имя/Видео
directory_path = D:/Медиа

[SETTINGS]
auto_create_dirs = yes
"""

import os
import sys
from config_manager import get_config_value, config_manager

# ========== ЗАГРУЗКА КОНФИГУРАЦИИ ==========

# Пути к файлам (автоматически нормализуются в config_manager)
FIRST_PLAY_LIST_PATH = get_config_value('PATHS', 'first_playlist')
SECOND_PLAY_LIST_PATH = get_config_value('PATHS', 'second_playlist')
DIFF_PLAY_LIST_PATH = get_config_value('PATHS', 'diff_playlist')
NEW_PATH = get_config_value('PATHS', 'new_path')
DIRECTORY_PATH = get_config_value('PATHS', 'directory_path')

# Файлы отчетов
SAVED_FILE_PATH = get_config_value('FILES', 'saved_file')
XSPF_DIFF_PATH = get_config_value('FILES', 'xspf_diff')
NOT_FOUND_PATH = get_config_value('FILES', 'not_found')

# Директории
PLAYLISTS_DIR = get_config_value('DIRECTORIES', 'playlists')
PLAYLISTS_EDITED_DIR = get_config_value('DIRECTORIES', 'playlists_edited')
BROKEN_LINKS_DIR = get_config_value('DIRECTORIES', 'broken_links')

# Сообщения
GOODBYE_MSG = get_config_value('SETTINGS', 'goodbye_msg')


# ========== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ==========

def update_paths_from_config():
    """Обновляет пути из конфигурационного файла."""
    global FIRST_PLAY_LIST_PATH, SECOND_PLAY_LIST_PATH, DIFF_PLAY_LIST_PATH
    global NEW_PATH, DIRECTORY_PATH, SAVED_FILE_PATH, XSPF_DIFF_PATH, NOT_FOUND_PATH
    global PLAYLISTS_DIR, PLAYLISTS_EDITED_DIR, BROKEN_LINKS_DIR, GOODBYE_MSG

    line_length = 26
    print("\n" + "=" * line_length)
    print(" ОБНОВЛЕНИЕ КОНФИГУРАЦИИ")
    print("=" * line_length)

    # Перезагружаем конфигурацию
    config_manager.load_config()

    # Принудительная перезагрузка конфига
    if config_manager.reload_config():

        # Обновляем все переменные
        FIRST_PLAY_LIST_PATH = get_config_value('PATHS', 'first_playlist')
        SECOND_PLAY_LIST_PATH = get_config_value('PATHS', 'second_playlist')
        DIFF_PLAY_LIST_PATH = get_config_value('PATHS', 'diff_playlist')
        NEW_PATH = get_config_value('PATHS', 'new_path')
        DIRECTORY_PATH = get_config_value('PATHS', 'directory_path')

        SAVED_FILE_PATH = get_config_value('FILES', 'saved_file')
        XSPF_DIFF_PATH = get_config_value('FILES', 'xspf_diff')
        NOT_FOUND_PATH = get_config_value('FILES', 'not_found')

        PLAYLISTS_DIR = get_config_value('DIRECTORIES', 'playlists')
        PLAYLISTS_EDITED_DIR = get_config_value('DIRECTORIES', 'playlists_edited')
        BROKEN_LINKS_DIR = get_config_value('DIRECTORIES', 'broken_links')

        GOODBYE_MSG = get_config_value('SETTINGS', 'goodbye_msg')

        print(f"[✓] Конфигурация успешно обновлена!")
        print(f"   new_path: {NEW_PATH}")
        print(f"   directory_path: {DIRECTORY_PATH}")
    else:
        print("[X] Не удалось обновить конфигурацию!")


def get_absolute_path(path: str) -> str:
    """Преобразует путь в абсолютный относительно директории программы."""
    if not path:
        return path

    # Если путь уже абсолютный
    if os.path.isabs(path):
        return path.replace('\\', '/')

    # Если путь содержит переменные окружения, не меняем его
    if '%' in path or '$' in path:
        return path

    # Делаем абсолютным относительно директории программы
    exe_dir = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(
        os.path.abspath(__file__))
    abs_path = os.path.join(exe_dir, path)
    return os.path.normpath(abs_path).replace('\\', '/')


config_manager.create_directories()

