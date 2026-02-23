"""
Модуль, содержащий константы для оформления (ширины, длины, цвета и т.д.)
всего проекта XSPF Playlist Tool.
"""

# ========== КОНСТАНТЫ ДЛЯ ОФОРМЛЕНИЯ (ШИРИНЫ, ДЛИНЫ) ==========
# Ширины заголовков и разделителей
PROGRAM_HEADER_WIDTH = 60
STATS_TABLE_WIDTH = 40
PROGRESS_BAR_LENGTH = 40
RESULT_SEPARATOR_WIDTH = 60
STATS_SEPARATOR_WIDTH = 60
REPORT_HEADER_WIDTH = 80

# Максимальные длины строк для отображения
MAX_PATH_DISPLAY_LENGTH = 50
MAX_PATH_DISPLAY_TRUNCATED_LENGTH = MAX_PATH_DISPLAY_LENGTH - 3
MAX_ITEM_DISPLAY_LENGTH = 55
MAX_ITEM_DISPLAY_TRUNCATED_LENGTH = MAX_ITEM_DISPLAY_LENGTH - 3

# Количество элементов для отображения
MAX_INFO_ITEMS_TO_SHOW = 5
MAX_NOT_FOUND_FILES_TO_SHOW = 10
MAX_BROKEN_LINKS_TO_SHOW_FULL = 5
NUMBER_OF_TRACKS_TO_SHOW = 5
MAX_REPLACEMENT_EXAMPLES = 3

# Интервалы обновления прогресса
ANALYSIS_PROGRESS_UPDATE_INTERVAL = 5
SMART_REPLACE_PROGRESS_UPDATE_INTERVAL = 5

# Максимальные значения для консоли
MAX_CONSOLE_WIDTH = 120
DEFAULT_CONSOLE_WIDTH_IF_FAILED = 80

# ========== КОНСТАНТЫ ДЛЯ ВРЕМЕНИ ==========
EXIT_COUNTDOWN_SECONDS = 3


# ========== КЛАСС ДЛЯ ЦВЕТОВ ==========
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


# ========== КОНСТАНТЫ ДЛЯ СТИЛЕЙ РАЗДЕЛИТЕЛЕЙ (utils.py) ==========
STATS_SEPARATOR_CHAR = '='
STATS_SEPARATOR_LENGTH = 60

# ========== КОНСТАНТЫ ДЛЯ ФОРМАТИРОВАНИЯ ВРЕМЕНИ (utils.py) ==========
DURATION_FORMAT = ".2f"


# ========== КОНСТАНТЫ ДЛЯ ОБНОВЛЕНИЯ КОНФИГУРАЦИИ и НАЗВАНИЙ СЕКЦИЙ И ПАРАМЕТРОВ(config.py) ==========
UPDATE_CONFIG_HEADER_WIDTH = 60

# Названия секций
SECTION_PATHS = 'PATHS'
SECTION_FILES = 'FILES'
SECTION_DIRECTORIES = 'DIRECTORIES'
SECTION_SETTINGS = 'SETTINGS'

# Параметры в секции PATHS
PARAM_FIRST_PLAYLIST = 'first_playlist'
PARAM_SECOND_PLAYLIST = 'second_playlist'
PARAM_DIFF_PLAYLIST = 'diff_playlist'
PARAM_NEW_PATH = 'new_path'
PARAM_DIRECTORY_PATH = 'directory_path'

# Параметры в секции FILES
PARAM_SAVED_FILE = 'saved_file'
PARAM_XSPF_DIFF = 'xspf_diff'
PARAM_NOT_FOUND = 'not_found'
PARAM_MERGED_PLAYLIST = 'merged_playlist'

# Параметры в секции DIRECTORIES
PARAM_PLAYLISTS_DIR = 'playlists'
PARAM_PLAYLISTS_EDITED_DIR = 'playlists_edited'
PARAM_BROKEN_LINKS_DIR = 'broken_links'

# Параметры в секции SETTINGS
PARAM_GOODBYE_MSG = 'goodbye_msg'
