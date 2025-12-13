#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Главный файл для запуска программы работы с XSPF плейлистами.
"""

import sys
from config import *
from playlist_analyzer import *


def display_menu() -> None:
    """Отображение меню программы."""
    print("\n" + "=" * 80)
    print("Программа для работы с XSPF плейлистами")
    print("=" * 80)

    menu_options = [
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
        "6. Выход из программы.",
        "   Будет выполнен выход из программы."
    ]

    for option in menu_options:
        print(option)


def get_user_choice() -> int:
    """Получение выбора пользователя."""
    while True:
        try:
            choice = int(input("\nВыберите один из вариантов от (1-6): "))
            if 1 <= choice <= 6:
                return choice
            else:
                print("Пожалуйста, введите число от 1 до 6.")
        except ValueError:
            print("Пожалуйста, введите корректное число.")


def main() -> None:
    """Основная функция программы."""
    while True:
        display_menu()
        choice = get_user_choice()

        if choice == 1:
            print(f"\nВы выбрали пункт {choice} - \"анализ плейлиста\".")
            analyze_playlist(FIRST_PLAY_LIST_PATH)

        elif choice == 2:
            print(f"\nВы выбрали пункт {choice} - \"простую замену пути\".")
            replace_path_simple(FIRST_PLAY_LIST_PATH, NEW_PATH)

        elif choice == 3:
            print(f"\nВы выбрали пункт {choice} - \"умную замену пути\".")
            replace_path_smart(FIRST_PLAY_LIST_PATH, DIRECTORY_PATH, NOT_FOUND_PATH)

        elif choice == 4:
            print(f"\nВы выбрали пункт {choice} - \"проверка 2х файлов на различия\".")
            checkin_xspf_diff(FIRST_PLAY_LIST_PATH, SECOND_PLAY_LIST_PATH, XSPF_DIFF_PATH)

        elif choice == 5:
            print(f"\nВы выбрали пункт {choice} - \"создание нового файла с различиями\".")
            create_new_file_with_diff(XSPF_DIFF_PATH, DIFF_PLAY_LIST_PATH)

        elif choice == 6:
            print(f"\nВы выбрали пункт {choice} - \"выход из программы\".")
            goodbye_msg(GOODBYE_MSG)
            sys.exit(0)


if __name__ == "__main__":
    # Проверяем существование конфигурационных файлов
    if not os.path.exists(FIRST_PLAY_LIST_PATH):
        print(f"Внимание: Файл плейлиста не найден: {FIRST_PLAY_LIST_PATH}")
        print("Пожалуйста, создайте файл плейлиста или обновите путь в config.py")

    # Запускаем программу
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nПрограмма прервана пользователем.")
        sys.exit(0)
    except Exception as e:
        print(f"\nПроизошла ошибка: {e}")
        sys.exit(1)
