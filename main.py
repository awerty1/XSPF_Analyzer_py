#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Главный файл для запуска программы работы с XSPF плейлистами.
"""

import sys
import os
import time

from config import *
from playlist_analyzer import *
from config_manager import config_manager


def display_menu() -> None:
    """Отображение меню программы."""
    LINE_WIDTH = 41
    print("\n" + "=" * LINE_WIDTH)
    print(" Программа для работы с XSPF плейлистами")
    print("=" * LINE_WIDTH)

    # Показываем пути (абсолютные)
    print(f"\nТУКУЩИЕ ПУТИ:")
    print(f"1. Основной плейлист: {FIRST_PLAY_LIST_PATH}")
    print(f"2. Второй плейлист: {SECOND_PLAY_LIST_PATH}")
    print()

    # Проверяем существование файлов
    exists1 = os.path.exists(FIRST_PLAY_LIST_PATH)
    exists2 = os.path.exists(SECOND_PLAY_LIST_PATH)

    if not exists1 or not exists2:
        print("\n[!]  ПРЕДУПРЕЖДЕНИЕ:")
        if not exists1:
            print(f"   • Основной плейлист не найден: {FIRST_PLAY_LIST_PATH}")
        if not exists2:
            print(f"   • Второй плейлист не найден: {SECOND_PLAY_LIST_PATH}")
        print("   Используйте пункт 0 для редактирования конфигурации")
        print()

    menu_options = [
        "0. Редактировать конфигурационный файл",
        "",
        "1. Анализ сломанных путей до файла.",
        "   Анализирует все сломанные ссылки в плейлисте и составляет отчет.",
        "",
        "2. Простая замена путей до файла.",
        "   Заменяет путь до папки, если все файлы находятся в одной папке.",
        "",
        "3. Умная замена путей до файла.",
        "   Ищет по названиям файлов в директории и в подпапках, а затем меняет путь.",
        "",
        "4. Проверка двух файлов 'XSPF' на различия.",
        "   Программа сравнивает два файла 'XSPF' и находит различия между ними.",
        "",
        "5. Создание нового файла с невстречающимися файлами после сравнения.",
        "   Будет создан новый файл 'XSPF', который будет содержать файлы,",
        "   присутствующие в одной версии, но отсутствующие в другой.",
        "",
        "6. Обновить пути из конфигурационного файла",
        "   Перезагрузит настройки из config.ini без перезапуска программы",
        "",
        "7. Показать текущие настройки",
        "   Отобразит все текущие пути и настройки",
        "",
        "8. Выход из программы.",
        "   Будет выполнен выход из программы."
    ]

    print("МЕНЮ:")
    for option in menu_options:
        print(option)


def get_user_choice() -> int:
    """Получение выбора пользователя."""
    while True:
        try:
            choice = int(input("\nВыберите один из вариантов от (0-8): "))
            if 0 <= choice <= 8:
                return choice
            else:
                print("Пожалуйста, введите число от 0 до 8.")
        except ValueError:
            print("Пожалуйста, введите корректное число.")


def show_current_settings() -> None:
    """Показывает текущие настройки программы."""
    print("\n" + "=" * 80)
    print("ТЕКУЩИЕ НАСТРОЙКИ ПРОГРАММЫ")
    print("=" * 80)

    print(f"\nДиректория программы: {config_manager.exe_dir}")
    print(f"Конфигурационный файл: {config_manager.config_path}")

    # Получаем ВСЕ значения напрямую из конфига
    first_playlist = get_config_value('PATHS', 'first_playlist')
    second_playlist = get_config_value('PATHS', 'second_playlist')
    diff_playlist = get_config_value('PATHS', 'diff_playlist')
    new_path = get_config_value('PATHS', 'new_path')
    directory_path = get_config_value('PATHS', 'directory_path')

    saved_file = get_config_value('FILES', 'saved_file')
    xspf_diff = get_config_value('FILES', 'xspf_diff')
    not_found = get_config_value('FILES', 'not_found')

    playlists_dir = get_config_value('DIRECTORIES', 'playlists')
    playlists_edited_dir = get_config_value('DIRECTORIES', 'playlists_edited')
    broken_links_dir = get_config_value('DIRECTORIES', 'broken_links')

    print(f"\n[ПУТИ]")
    print(f"Основной плейлист: {first_playlist}")
    print(f"  Существует: {'[✓] Да' if os.path.exists(first_playlist) else '[X] Нет'}")
    print(f"Второй плейлист: {second_playlist}")
    print(f"  Существует: {'[✓] Да' if os.path.exists(second_playlist) else '[X] Нет'}")
    print(f"Плейлист разницы: {diff_playlist}")
    print(f"Путь для простой замены: {new_path}")
    print(f"Директория для умного поиска: {directory_path}")
    print(f"  Существует: {'[✓] Да' if os.path.exists(directory_path) else '[X] Нет'}")

    print(f"\n[ФАЙЛЫ ОТЧЕТОВ]")
    print(f"Отчет о сломанных ссылках: {saved_file}")
    print(f"Файл различий: {xspf_diff}")
    print(f"Файл ненайденных файлов: {not_found}")

    print(f"\n[ДИРЕКТОРИИ]")
    print(f"Плейлисты: {playlists_dir}")
    print(f"  Существует: {'[✓] Да' if os.path.exists(playlists_dir) else '[X] Нет'}")
    print(f"Отредактированные плейлисты: {playlists_edited_dir}")
    print(f"  Существует: {'[✓] Да' if os.path.exists(playlists_edited_dir) else '[X] Нет'}")
    print(f"Сломанные ссылки: {broken_links_dir}")
    print(f"  Существует: {'[✓] Да' if os.path.exists(broken_links_dir) else '[X] Нет'}")

    input("\nНажмите Enter для продолжения...")

    # print(f"\n[ПУТИ]")
    # print(f"Основной плейлист: {FIRST_PLAY_LIST_PATH}")
    # print(f"  Существует: {'✅ Да' if os.path.exists(FIRST_PLAY_LIST_PATH) else '❌ Нет'}")
    # print(f"Второй плейлист: {SECOND_PLAY_LIST_PATH}")
    # print(f"  Существует: {'✅ Да' if os.path.exists(SECOND_PLAY_LIST_PATH) else '❌ Нет'}")
    # print(f"Плейлист разницы: {DIFF_PLAY_LIST_PATH}")
    # print(f"Путь для простой замены: {NEW_PATH}")
    # print(f"Директория для умного поиска: {DIRECTORY_PATH}")
    # print(f"  Существует: {'✅ Да' if os.path.exists(DIRECTORY_PATH) else '❌ Нет'}")
    #
    # print(f"\n[ФАЙЛЫ ОТЧЕТОВ]")
    # print(f"Отчет о сломанных ссылках: {SAVED_FILE_PATH}")
    # print(f"Файл различий: {XSPF_DIFF_PATH}")
    # print(f"Файл ненайденных файлов: {NOT_FOUND_PATH}")
    #
    # print(f"\n[ДИРЕКТОРИИ]")
    # print(f"Плейлисты: {PLAYLISTS_DIR}")
    # print(f"  Существует: {'✅ Да' if os.path.exists(PLAYLISTS_DIR) else '❌ Нет'}")
    # print(f"Отредактированные плейлисты: {PLAYLISTS_EDITED_DIR}")
    # print(f"  Существует: {'✅ Да' if os.path.exists(PLAYLISTS_EDITED_DIR) else '❌ Нет'}")
    # print(f"Сломанные ссылки: {BROKEN_LINKS_DIR}")
    # print(f"  Существует: {'✅ Да' if os.path.exists(BROKEN_LINKS_DIR) else '❌ Нет'}")
    #
    # input("\nНажмите Enter для продолжения...")


def main() -> None:
    """Основная функция программы."""
    global update_paths_from_config
    print(f"\n")
    print("=" * 20)
    print(" XSPF PLAYLIST TOOL")
    print("=" * 20)
    print(f"\nВерсия: 1.0")
    print(f"Директория программы: {config_manager.exe_dir}")
    print(f"Конфигурационный файл: {config_manager.config_path}")

    # Создаем дефолтный config.ini если его нет
    if not os.path.exists(config_manager.config_path):
        print("\n[!]  Конфигурационный файл не найден!")
        print("Создаю файл с настройками по умолчанию...")
        config_manager.create_default_config()
        config_manager.load_config()
        from config_example import update_paths_from_config
        update_paths_from_config()

    print("\nИспользуйте пункт 0 в меню для редактирования настроек")
    print("Все пути автоматически преобразуются в абсолютные относительно программы")

    input("\nНажмите Enter для продолжения...")

    while True:
        display_menu()
        choice = get_user_choice()

        if choice == 0:
            # Редактирование конфигурации
            config_manager.edit_config_interactively()
            # Обновляем пути после редактирования
            update_paths_from_config()

        elif choice == 1:
            print(f"\nВы выбрали пункт {choice} - \"анализ плейлиста\".")
            if os.path.exists(FIRST_PLAY_LIST_PATH):
                analyze_playlist(FIRST_PLAY_LIST_PATH)
            else:
                print(f"[X] Файл не найден: {FIRST_PLAY_LIST_PATH}")
                print("   Используйте пункт 0 для настройки правильного пути")

        elif choice == 2:
            print(f"\nВы выбрали пункт {choice} - \"простую замену пути\".")
            if os.path.exists(FIRST_PLAY_LIST_PATH):
                print(f"\nИспользуется путь для замены: {NEW_PATH}")
                replace_path_simple(FIRST_PLAY_LIST_PATH, NEW_PATH)
            else:
                print(f"[X] Файл плейлиста не найден: {FIRST_PLAY_LIST_PATH}")

        elif choice == 3:
            print(f"\nВы выбрали пункт {choice} - \"умную замену пути\".")
            if os.path.exists(FIRST_PLAY_LIST_PATH):
                if os.path.exists(DIRECTORY_PATH):
                    print(f"\nИспользуется папка для поиска: {DIRECTORY_PATH}")
                    replace_path_smart(FIRST_PLAY_LIST_PATH, DIRECTORY_PATH, NOT_FOUND_PATH)
                else:
                    print(f"[X] Директория для поиска не найдена: {DIRECTORY_PATH}")
                    print("   Используйте пункт 0 для настройки правильного пути")
            else:
                print(f"[X] Файл плейлиста не найден: {FIRST_PLAY_LIST_PATH}")

        elif choice == 4:
            print(f"\nВы выбрали пункт {choice} - \"проверка 2х файлов на различия\".")
            if os.path.exists(FIRST_PLAY_LIST_PATH) and os.path.exists(SECOND_PLAY_LIST_PATH):
                checkin_xspf_diff(FIRST_PLAY_LIST_PATH, SECOND_PLAY_LIST_PATH, XSPF_DIFF_PATH)
            else:
                print("[X] Один или оба файла плейлистов не найдены:")
                if not os.path.exists(FIRST_PLAY_LIST_PATH):
                    print(f"   • {FIRST_PLAY_LIST_PATH}")
                if not os.path.exists(SECOND_PLAY_LIST_PATH):
                    print(f"   • {SECOND_PLAY_LIST_PATH}")

        elif choice == 5:
            print(f"\nВы выбрали пункт {choice} - \"создание нового файла с различиями\".")
            create_new_file_with_diff(XSPF_DIFF_PATH, DIFF_PLAY_LIST_PATH)

        elif choice == 6:
            print(f"\nВы выбрали пункт {choice} - \"обновление путей из конфигурационного файла\".")
            update_paths_from_config()
            print("[✓] Настройки успешно обновлены!")

        elif choice == 7:
            print(f"\nВы выбрали пункт {choice} - \"показать текущие настройки\".")
            show_current_settings()

        elif choice == 8:
            print(f"\nВы выбрали пункт {choice} - \"выход из программы\".")
            goodbye_msg(GOODBYE_MSG)

            # Добавляем ожидание 3 секунды
            print("Программа завершится через 5 секунд...")
            time.sleep(5)

            sys.exit(0)


if __name__ == "__main__":
    # Запускаем программу
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nПрограмма прервана пользователем.")
        sys.exit(0)
    except Exception as e:
        print(f"\nПроизошла ошибка: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
