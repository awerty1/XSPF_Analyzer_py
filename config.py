"""
Конфигурационный модуль для работы с XSPF плейлистами.
Использует config.ini файл для хранения настроек.
"""

import os
import sys

import styling_constants as sc
from config_manager import get_config_value, config_manager


# ========== ФУНКЦИИ ДЛЯ ПОЛУЧЕНИЯ АКТУАЛЬНЫХ ПУТЕЙ ==========

def get_first_playlist_path() -> str:
    """Получить путь к первому плейлисту."""
    return get_config_value(sc.SECTION_PATHS, sc.PARAM_FIRST_PLAYLIST)


def get_second_playlist_path() -> str:
    """Получить путь ко второму плейлисту."""
    return get_config_value(sc.SECTION_PATHS, sc.PARAM_SECOND_PLAYLIST)


def get_diff_playlist_path() -> str:
    """Получить путь к плейлисту с различиями."""
    return get_config_value(sc.SECTION_PATHS, sc.PARAM_DIFF_PLAYLIST)


def get_new_path() -> str:
    """Получить путь для простой замены."""
    return get_config_value(sc.SECTION_PATHS, sc.PARAM_NEW_PATH)


def get_directory_path() -> str:
    """Получить путь для умного поиска."""
    return get_config_value(sc.SECTION_PATHS, sc.PARAM_DIRECTORY_PATH)


def get_saved_file_path() -> str:
    """Получить путь к файлу с сохраненными ссылками."""
    return get_config_value(sc.SECTION_FILES, sc.PARAM_SAVED_FILE)


def get_xspf_diff_path() -> str:
    """Получить путь к файлу различий."""
    return get_config_value(sc.SECTION_FILES, sc.PARAM_XSPF_DIFF)


def get_not_found_path() -> str:
    """Получить путь к файлу ненайденных файлов."""
    return get_config_value(sc.SECTION_FILES, sc.PARAM_NOT_FOUND)


def get_playlists_dir() -> str:
    """Получить директорию плейлистов."""
    return get_config_value(sc.SECTION_DIRECTORIES, sc.PARAM_PLAYLISTS_DIR)


def get_playlists_edited_dir() -> str:
    """Получить директорию отредактированных плейлистов."""
    return get_config_value(sc.SECTION_DIRECTORIES, sc.PARAM_PLAYLISTS_EDITED_DIR)


def get_broken_links_dir() -> str:
    """Получить директорию сломанных ссылок."""
    return get_config_value(sc.SECTION_DIRECTORIES, sc.PARAM_BROKEN_LINKS_DIR)


def get_goodbye_msg() -> str:
    """Получить прощальное сообщение."""
    return get_config_value(sc.SECTION_SETTINGS, sc.PARAM_GOODBYE_MSG)


def get_merged_playlist_path() -> str:
    """Получить путь к объединённому плейлисту."""
    return get_config_value(sc.SECTION_FILES, sc.PARAM_MERGED_PLAYLIST)

# ========== ГЛОБАЛЬНЫЕ ПЕРЕМЕННЫЕ ДЛЯ СОВМЕСТИМОСТИ ==========
# Инициализируем при старте программы


FIRST_PLAY_LIST_PATH = get_first_playlist_path()
SECOND_PLAY_LIST_PATH = get_second_playlist_path()
DIFF_PLAY_LIST_PATH = get_diff_playlist_path()
NEW_PATH = get_new_path()
DIRECTORY_PATH = get_directory_path()
SAVED_FILE_PATH = get_saved_file_path()
XSPF_DIFF_PATH = get_xspf_diff_path()
NOT_FOUND_PATH = get_not_found_path()
PLAYLISTS_DIR = get_playlists_dir()
PLAYLISTS_EDITED_DIR = get_playlists_edited_dir()
BROKEN_LINKS_DIR = get_broken_links_dir()
GOODBYE_MSG = get_goodbye_msg()
MERGED_PLAYLIST_PATH = get_merged_playlist_path()


# ========== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ==========
def update_paths_from_config() -> bool:
    """Обновляет пути из конфигурационного файла."""
    global FIRST_PLAY_LIST_PATH, SECOND_PLAY_LIST_PATH, DIFF_PLAY_LIST_PATH
    global NEW_PATH, DIRECTORY_PATH, SAVED_FILE_PATH, XSPF_DIFF_PATH, NOT_FOUND_PATH
    global PLAYLISTS_DIR, PLAYLISTS_EDITED_DIR, BROKEN_LINKS_DIR, GOODBYE_MSG
    global MERGED_PLAYLIST_PATH

    line_length = sc.UPDATE_CONFIG_HEADER_WIDTH
    print("\n" + "=" * line_length)
    print(" ОБНОВЛЕНИЕ КОНФИГУРАЦИИ")
    print("=" * line_length)

    # Перезагружаем конфигурацию
    if config_manager.load_config():
        # Обновляем все переменные
        FIRST_PLAY_LIST_PATH = get_first_playlist_path()
        SECOND_PLAY_LIST_PATH = get_second_playlist_path()
        DIFF_PLAY_LIST_PATH = get_diff_playlist_path()
        NEW_PATH = get_new_path()
        DIRECTORY_PATH = get_directory_path()

        SAVED_FILE_PATH = get_saved_file_path()
        XSPF_DIFF_PATH = get_xspf_diff_path()
        NOT_FOUND_PATH = get_not_found_path()

        PLAYLISTS_DIR = get_playlists_dir()
        PLAYLISTS_EDITED_DIR = get_playlists_edited_dir()
        BROKEN_LINKS_DIR = get_broken_links_dir()

        GOODBYE_MSG = get_goodbye_msg()
        MERGED_PLAYLIST_PATH = get_merged_playlist_path()
        print(f"[✓] Конфигурация успешно обновлена!")
        print(f"   new_path: {NEW_PATH}")
        print(f"   directory_path: {DIRECTORY_PATH}")
        return True
    else:
        print("[X] Не удалось обновить конфигурацию!")
        return False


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
