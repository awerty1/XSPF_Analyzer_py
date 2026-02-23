# Description
Program to help with repairs playlists format XSPF.

# Functions
1. 🧐📂 Analysis for broken paths. The program helps identify any broken paths within the XSPF playlist. 
This can be useful for finding and fixing paths that are no longer valid or accessible.
2. 🔄📂 Simple replacing paths(!There are no other folders in the folder!). It allows you to replace paths within the 
playlist to a specific directory in which all files without sub folders are located. This is handy if you want to fix broken paths ones.
3. 🔄📂 Smart replacing paths(!There are other folders in the folder!). Performs intelligent path replacement. 
It scans all sub folders within a specified folder and searches for file names. 
If a matching file name is found, it updates the file path in the corresponding XSPF file. 
If file names are repeated, records information about this.
4. 📃🔍 Checking 2 files XSPF for difference. The program can compare two XSPF files and highlight the differences between them. 
This feature helps you identify any additions, removals, or modifications made between the two versions.
5. 📂➕💾 Create a new file with new files by difference. 
It offers the ability to create a new XSPF file that contains the files present in one version but not in another. 
This feature helps you keep your playlist up to date by adding any new files that might have been added since the last update.

# Realisation/examples
1. For "analysis for broken paths" will created `broken_link.txt` file with report.
2. For "simple replacing paths" will create new one with added `_siedited` text in name of file `.xspf`.
3. For "smart replacing paths" will create new one with added `_smedited` text in name of file `.xspf`. 
Also, will be created `file_not_found.txt`. 
Information about duplicate files is written to the file `file_not_found.txt`.
4. For "checking 2 files XSPF for difference" will create `xspf_diff.txt` file with report.
5. For "create a new file with new files by difference" will create `diff_playlist.xspf` playlist.


# Project structure
```chatinput
xspf_playlist_tool/
│
├── config.py              # Конфигурация проекта
├── main.py                # Основной файл запуска
├── playlist_analyzer.py   # Основная логика работы с плейлистами
├── utils.py               # Вспомогательные функции
│
├── playlists_edited/      # Папка для отредактированных плейлистов (создастся автоматически)
├── broken_links/          # Папка для отчетов (создастся автоматически)
│
├── requirements.txt       # Зависимости Python
└── README.md              # Описание проекта
```

# PyInstaller
1. Установите PyInstaller:
    `pip install pyinstaller`
2. Создайте main.spec файл в корне проекта
3. Соберите .exe файл:
    ```
    # Для сборки одного файла
    pyinstaller --onefile main.spec
    
    # Или для сборки с отдельной папкой (рекомендуется для отладки)
    pyinstaller main.spec
    ```
4. Если нужна кастомизация сборки:
    ```
    # С одной иконкой
    pyinstaller --onefile --icon=icon.ico main.spec
    
    # Без консольного окна (только для GUI приложений)
    pyinstaller --onefile --noconsole main.spec
    
    # С дополнительными параметрами
    pyinstaller --onefile --add-data "config.py;." --add-data "playlist_analyzer.py;." main.py
    ```
5. 

#TODO
1. Баг разницы если файлов 0(5 режим) +
Вы выбрали пункт 5 - "создание нового файла с различиями".
Создание плейлиста из разницы завершено.
Новый плейлист: playlists/diff_playlist.xspf
Добавлено треков: 0
2. Файл xspf_diff.txt создается только после выхода из программы +
broken_links\broken_links.txt (1)
Новый плейлист: playlists\playlists_edited\playlist_siedited.xspf (3)
3. Не работает сравнение 2х плейлистов(4), хотя там разные размеры файлов +
4. Если неправильно указать путь в NEW_PATH = "Q:\Films\FF\NEW\ (слеши в другую сторону)
5. В 1ом пункте нужна статистика и count (feature)
6. Во 2ом пункте папка не playlist_edited, а playlists/playlist_edited +
7. Не ставит %20 если в названии папки есть пробел /text example/ +
8. В 3ем пункте не находит файл, т.к. в названии остается символ "#39;s" +
9. В 3ем пункте находит одинаковые файлы в files_not_found.txt +
10. playlists_edited сохраняются в playlist/playlists_edited +
11. Вы выбрали пункт 4 - "проверка 2х файлов на различия". (создание файла xspf_diff.txt при отсутствии разницы) +
Сравнение завершено.
Файл с различиями: broken_links\xspf_diff.txt
Файлов только в playlist2.xspf: 0
Файлов только в playlist.xspf: 0
12. Объединение двух плейлистов (feature)
13. Добавить spec для PyInstaller +
14. Не показывается дебаг при show_debug_info = no
15. Добавить 3 секунды перед выходом +
16. Убрать ? из консоли
17. Отредактировать длину и ширину =
18. Если делаем новое сравнение, то создавать новое название исходящего файла +1 если он существует
19. Количество добавленных треков(статистика) в replace_path_smart
20. Статистика в analyze_playlist
21. Статистика в replace_path_simple
22. Пути вместо надписей yes/no
    ```
    auto_create_dirs = C:/Users/lipss/PycharmProjects/XSPF_Analyzer_py/dist/yes
    [DEBUG normalize_path] Входной путь: 'no'
    [DEBUG normalize_path] Сделан абсолютным, результат: 'C:/Users/lipss/PycharmProjects/XSPF_Analyzer_py/dist/no'
    use_relative_paths = C:/Users/lipss/PycharmProjects/XSPF_Analyzer_py/dist/no
    ```
23. Вынести goodbye_msg из конфиг файла


# RU version

# XSPF Playlist Tool

**Утилита для анализа и восстановления XSPF-плейлистов**

Программа для помощи в ремонте и управлении плейлистами формата XSPF.

## Функции

1.  **🧐📂 Анализ на сломанные пути.** Программа помогает выявить все "сломанные" (несуществующие) пути в XSPF-плейлисте. Это полезно для поиска и исправления ссылок, которые больше не являются действительными или доступными.
2.  **🔄📂 Простая замена путей.** Позволяет заменить базовый путь для всех файлов в плейлисте. Удобно, если все файлы были перемещены в одну директорию, и нужно обновить только начальную часть пути.
3.  **🔄📂 Умная замена путей.** Выполняет интеллектуальную замену путей. Сканирует указанную директорию и все её поддиректории, ищет файлы по имени, и если находит совпадение, обновляет путь в XSPF-файле. Если файлы с одинаковыми именами найдены в нескольких местах, информация о дубликатах записывается в отчёт.
4.  **📃🔍 Сравнение двух XSPF-файлов.** Программа может сравнить два XSPF-файла и выделить различия между ними. Эта функция помогает определить, какие треки уникальны для каждого из плейлистов.
5.  **📂➕💾 Создание нового плейлиста из различий.** Предлагает возможность создать новый XSPF-файл, содержащий треки, найденные в одном из плейлистов, но отсутствующие в другом (на основе отчёта различий).

## Реализация / Примеры

1.  Для **"анализа сломанных путей"** создаётся файл отчёта (по умолчанию `broken_links/broken_links.txt`).
2.  Для **"простой замены путей"** создаётся новый плейлист с добавлением `_siedited` к имени файла (например, `playlist_siedited.xspf`).
3.  Для **"умной замены путей"** создаётся новый плейлист с добавлением `_smedited` к имени файла (например, `playlist_smedited.xspf`). Также создаётся файл отчёта `files_not_found.txt`, содержащий список файлов, которые не были найдены, и информацию о дубликатах.
4.  Для **"сравнения двух XSPF-файлов"** создаётся файл отчёта `xspf_diff.txt`, содержащий различия.
5.  Для **"создания нового плейлиста из различий"** создаётся новый XSPF-файл (например, `diff_playlist.xspf`) на основе данных из `xspf_diff.txt`.

## Структура проекта
```chatinput
xspf_playlist_tool/
│
├── main.py                 # Основной файл запуска программы
├── ui.py                   # Модуль для централизованного управления пользовательским интерфейсом
├── config_manager.py       # Менеджер конфигурации (чтение/запись config.ini)
├── config.py               # Функции для получения актуальных путей из config_manager
├── playlist_analyzer.py    # Основная логика анализа, замены, сравнения плейлистов
├── utils.py                # Вспомогательные функции (парсинг XSPF, работа с путями, статистика)
├── styling_constants.py    # Константы для оформления (цвета, ширины, и т.д.)
│
├── playlists/              # Папка для исходных плейлистов (по умолчанию)
├── playlists_edited/       # Папка для отредактированных плейлистов (создаётся автоматически)
├── broken_links/           # Папка для отчётов (создаётся автоматически)
│
├── config.ini              # Файл конфигурации (создаётся автоматически при первом запуске)
├── requirements.txt        # Зависимости Python (если есть)
└── README.md               # Описание проекта (этот файл)
```

## PyInstaller

1.  Установите PyInstaller:
    `pip install pyinstaller`
2.  Создайте `main.spec` файл в корне проекта (при необходимости настроить сборку).
3.  Соберите `.exe` файл:
    ```bash
    # Для сборки одного файла (рекомендуется)
    pyinstaller --onefile main.spec

    # Или для сборки с отдельной папкой (рекомендуется для отладки)
    pyinstaller main.spec
    ```
4.  Примеры кастомизации сборки:
    ```bash
    # С иконкой
    pyinstaller --onefile --icon=icon.ico main.spec

    # С дополнительными файлами (например, config.ini)
    pyinstaller --onefile --add-data "config.ini;." main.spec

    # Без консольного окна (только для GUI приложений, здесь не подходит)
    # pyinstaller --onefile --noconsole main.spec
    ```


