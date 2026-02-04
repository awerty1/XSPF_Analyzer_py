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


# def get_absolute_path(path: str) -> str:
#     """Преобразует путь в абсолютный относительно директории программы."""
#     if not path:
#         return path
#
#     # Если путь уже абсолютный
#     if os.path.isabs(path):
#         return path.replace('\\', '/')
#
#     # Если путь содержит переменные окружения, не меняем его
#     if '%' in path or '$' in path:
#         return path
#
#     # Делаем абсолютным относительно директории программы
#     exe_dir = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(
#         os.path.abspath(__file__))
#     abs_path = os.path.join(exe_dir, path)
#     return os.path.normpath(abs_path).replace('\\', '/')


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

# def update_paths_from_config():
#     """Обновляет пути из конфигурационного файла."""
#     global FIRST_PLAY_LIST_PATH, SECOND_PLAY_LIST_PATH, DIFF_PLAY_LIST_PATH
#     global NEW_PATH, DIRECTORY_PATH, SAVED_FILE_PATH, XSPF_DIFF_PATH, NOT_FOUND_PATH
#     global PLAYLISTS_DIR, PLAYLISTS_EDITED_DIR, BROKEN_LINKS_DIR, GOODBYE_MSG
#
#     # Перезагружаем конфигурацию
#     config_manager.load_config()
#
#     # Обновляем все переменные
#     FIRST_PLAY_LIST_PATH = get_config_value('PATHS', 'first_playlist')
#     SECOND_PLAY_LIST_PATH = get_config_value('PATHS', 'second_playlist')
#     DIFF_PLAY_LIST_PATH = get_config_value('PATHS', 'diff_playlist')
#     NEW_PATH = get_config_value('PATHS', 'new_path')
#     DIRECTORY_PATH = get_config_value('PATHS', 'directory_path')
#
#     SAVED_FILE_PATH = get_config_value('FILES', 'saved_file')
#     XSPF_DIFF_PATH = get_config_value('FILES', 'xspf_diff')
#     NOT_FOUND_PATH = get_config_value('FILES', 'not_found')
#
#     PLAYLISTS_DIR = get_config_value('DIRECTORIES', 'playlists')
#     PLAYLISTS_EDITED_DIR = get_config_value('DIRECTORIES', 'playlists_edited')
#     BROKEN_LINKS_DIR = get_config_value('DIRECTORIES', 'broken_links')
#
#     GOODBYE_MSG = get_config_value('SETTINGS', 'goodbye_msg')
#
#     print("Пути обновлены из конфигурационного файла")

def update_paths_from_config():
    """Обновляет пути из конфигурационного файла."""
    global FIRST_PLAY_LIST_PATH, SECOND_PLAY_LIST_PATH, DIFF_PLAY_LIST_PATH
    global NEW_PATH, DIRECTORY_PATH, SAVED_FILE_PATH, XSPF_DIFF_PATH, NOT_FOUND_PATH
    global PLAYLISTS_DIR, PLAYLISTS_EDITED_DIR, BROKEN_LINKS_DIR, GOODBYE_MSG

    print("\n" + "=" * 40)
    print(" ОБНОВЛЕНИЕ КОНФИГУРАЦИИ")
    print("=" * 40)

    # Включим отладку для загрузки
    # print(f"[DEBUG update_paths] Начинаю загрузку конфига...")

    # Принудительная перезагрузка конфига
    if config_manager.reload_config():
        # print(f"[DEBUG update_paths] Конфиг успешно перезагружен")

        # Обновляем все переменные
        FIRST_PLAY_LIST_PATH = get_config_value('PATHS', 'first_playlist')
        SECOND_PLAY_LIST_PATH = get_config_value('PATHS', 'second_playlist')
        DIFF_PLAY_LIST_PATH = get_config_value('PATHS', 'diff_playlist')
        NEW_PATH = get_config_value('PATHS', 'new_path')
        DIRECTORY_PATH = get_config_value('PATHS', 'directory_path')

        # print(f"[DEBUG update_paths] NEW_PATH = '{NEW_PATH}'")
        # print(f"[DEBUG update_paths] DIRECTORY_PATH = '{DIRECTORY_PATH}'")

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


# def create_directories():
#     """Создает необходимые директории."""
#     directories_to_create = [
#         PLAYLISTS_DIR,
#         PLAYLISTS_EDITED_DIR,
#         BROKEN_LINKS_DIR,
#         os.path.dirname(SAVED_FILE_PATH) if SAVED_FILE_PATH else None,
#         os.path.dirname(XSPF_DIFF_PATH) if XSPF_DIFF_PATH else None,
#         os.path.dirname(NOT_FOUND_PATH) if NOT_FOUND_PATH else None,
#     ]
#
#     for directory in directories_to_create:
#         if directory and not os.path.exists(directory):
#             try:
#                 os.makedirs(directory, exist_ok=True)
#                 print(f"Создана директория: {directory}")
#             except Exception as e:
#                 print(f"Ошибка при создании директории {directory}: {e}")
#
#
# # Автоматически создаем директории при импорте
# create_directories()
config_manager.create_directories()

# #!/usr/bin/env python3
# # -*- coding: utf-8 -*-
# """
# Конфигурационный файл для работы с XSPF плейлистами.
# Замените пути на актуальные для вашей системы.
# """
#
# import os
#
# # Пути до текстовых файлов .txt
# SAVED_FILE_PATH = os.path.join("broken_links", "broken_links.txt")
# XSPF_DIFF_PATH = os.path.join("broken_links", "xspf_diff.txt")
# NOT_FOUND_PATH = os.path.join("broken_links", "files_not_found.txt")
#
# # Пути до файлов .xspf
# FIRST_PLAY_LIST_PATH = "playlists/playlist.xspf"
# #FIRST_PLAY_LIST_PATH = "playlists/playlist2.xspf"
# SECOND_PLAY_LIST_PATH = "playlists/playlist2.xspf"
# DIFF_PLAY_LIST_PATH = "playlists/diff_playlist.xspf"
#
# # Пути до папок
# NEW_PATH = ""
# DIRECTORY_PATH = ""
#
# # Сообщение пользователю
# GOODBYE_MSG = "Вы успешно вышли из программы. Хорошего вам дня!"
#
# # Создаем необходимые директории если их нет
# os.makedirs("broken_links", exist_ok=True)
# os.makedirs("playlists_edited", exist_ok=True)
# os.makedirs("playlists", exist_ok=True)
