#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Главный файл для запуска программы работы с XSPF плейлистами.
"""

import sys
import os
import time
import traceback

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
    print(f"\nТЕКУЩИЕ ПУТИ:")
    print(f"1. Основной плейлист: {get_first_playlist_path()}")
    print(f"2. Второй плейлист: {get_second_playlist_path()}")
    print()

    # Проверяем существование файлов
    exists1 = os.path.exists(get_first_playlist_path())
    exists2 = os.path.exists(get_second_playlist_path())

    if not exists1 or not exists2:
        print("\n[!]  ПРЕДУПРЕЖДЕНИЕ:")
        if not exists1:
            print(f"   • Основной плейлист не найден: {get_first_playlist_path()}")
        if not exists2:
            print(f"   • Второй плейлист не найден: {get_second_playlist_path()}")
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

    print(f"\n[ПУТИ]")
    print(f"Основной плейлист: {get_first_playlist_path()}")
    print(f"  Существует: {'[✓] Да' if os.path.exists(get_first_playlist_path()) else '[X] Нет'}")
    print(f"Второй плейлист: {get_second_playlist_path()}")
    print(f"  Существует: {'[✓] Да' if os.path.exists(get_second_playlist_path()) else '[X] Нет'}")
    print(f"Плейлист разницы: {get_diff_playlist_path()}")
    print(f"Путь для простой замены: {get_new_path()}")
    print(f"Директория для умного поиска: {get_directory_path()}")
    print(f"  Существует: {'[✓] Да' if os.path.exists(get_directory_path()) else '[X] Нет'}")

    print(f"\n[ФАЙЛЫ ОТЧЕТОВ]")
    print(f"Отчет о сломанных ссылках: {get_saved_file_path()}")
    print(f"Файл различий: {get_xspf_diff_path()}")
    print(f"Файл ненайденных файлов: {get_not_found_path()}")

    print(f"\n[ДИРЕКТОРИИ]")
    print(f"Плейлисты: {get_playlists_dir()}")
    print(f"  Существует: {'[✓] Да' if os.path.exists(get_playlists_dir()) else '[X] Нет'}")
    print(f"Отредактированные плейлисты: {get_playlists_edited_dir()}")
    print(f"  Существует: {'[✓] Да' if os.path.exists(get_playlists_edited_dir()) else '[X] Нет'}")
    print(f"Сломанные ссылки: {get_broken_links_dir()}")
    print(f"  Существует: {'[✓] Да' if os.path.exists(get_broken_links_dir()) else '[X] Нет'}")

    input("\nНажмите Enter для продолжения...")


def main() -> None:
    """Основная функция программы."""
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
            if os.path.exists(get_first_playlist_path()):
                analyze_playlist(get_first_playlist_path())
            else:
                print(f"[X] Файл не найден: {get_first_playlist_path()}")
                print("   Используйте пункт 0 для настройки правильного пути")

        elif choice == 2:
            print(f"\nВы выбрали пункт {choice} - \"простую замену пути\".")
            if os.path.exists(get_first_playlist_path()):
                print(f"\nИспользуется путь для замены: {get_new_path()}")
                replace_path_simple(get_first_playlist_path(), get_new_path())
            else:
                print(f"[X] Файл плейлиста не найден: {get_first_playlist_path()}")

        elif choice == 3:
            print(f"\nВы выбрали пункт {choice} - \"умную замену пути\".")
            if os.path.exists(get_first_playlist_path()):
                if os.path.exists(get_directory_path()):
                    print(f"\nИспользуется папка для поиска: {get_directory_path()}")
                    replace_path_smart(get_first_playlist_path(), get_directory_path(), get_not_found_path())
                else:
                    print(f"[X] Директория для поиска не найдена: {get_directory_path()}")
                    print("   Используйте пункт 0 для настройки правильного пути")
            else:
                print(f"[X] Файл плейлиста не найден: {get_first_playlist_path()}")

        elif choice == 4:
            print(f"\nВы выбрали пункт {choice} - \"проверка 2х файлов на различия\".")
            if os.path.exists(get_first_playlist_path()) and os.path.exists(get_second_playlist_path()):
                checkin_xspf_diff(get_first_playlist_path(), get_second_playlist_path(), get_xspf_diff_path())
            else:
                print("[X] Один или оба файла плейлистов не найдены:")
                if not os.path.exists(get_first_playlist_path()):
                    print(f"   • {get_first_playlist_path()}")
                if not os.path.exists(get_second_playlist_path()):
                    print(f"   • {get_second_playlist_path()}")

        elif choice == 5:
            print(f"\nВы выбрали пункт {choice} - \"создание нового файла с различиями\".")
            create_new_file_with_diff(get_xspf_diff_path(), get_diff_playlist_path())

        elif choice == 6:
            print(f"\nВы выбрали пункт {choice} - \"обновление путей из конфигурационного файла\".")
            if update_paths_from_config():
                print(f"[✓] Настройки успешно обновлены!")
            else:
                print(f"[X] Не удалось обновить настройки!")
                print("    Используйте пункт 0 для редактирования конфигурации.")
                print("    Или проверьте наличие файла config.ini в директории программы.")

        elif choice == 7:
            print(f"\nВы выбрали пункт {choice} - \"показать текущие настройки\".")
            show_current_settings()

        elif choice == 8:
            print(f"\nВы выбрали пункт {choice} - \"выход из программы\".")
            goodbye_msg(get_goodbye_msg())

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

        traceback.print_exc()
        sys.exit(1)
