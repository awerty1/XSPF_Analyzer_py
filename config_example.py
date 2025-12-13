#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Конфигурационный файл для работы с XSPF плейлистами.
Замените пути на актуальные для вашей системы.
"""

import os

# Пути до текстовых файлов .txt
SAVED_FILE_PATH = os.path.join("broken_links", "broken_links.txt")
XSPF_DIFF_PATH = os.path.join("broken_links", "xspf_diff.txt")
NOT_FOUND_PATH = os.path.join("broken_links", "files_not_found.txt")

# Пути до файлов .xspf
FIRST_PLAY_LIST_PATH = "playlists/playlist.xspf"
SECOND_PLAY_LIST_PATH = "playlists/playlist2.xspf"
DIFF_PLAY_LIST_PATH = "playlists/diff_playlist.xspf"

# Пути до папок
NEW_PATH = "/new_path/to/file"
DIRECTORY_PATH = "/directory_path/to/file"

# Сообщение пользователю
GOODBYE_MSG = "Вы успешно вышли из программы. Хорошего вам дня!"

# Создаем необходимые директории если их нет
os.makedirs("broken_links", exist_ok=True)
os.makedirs("playlists_edited", exist_ok=True)
os.makedirs("playlists", exist_ok=True)