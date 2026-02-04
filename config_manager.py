#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Менеджер конфигурации для работы с config.ini файлом.
"""

import os
import sys
import configparser
from typing import Dict, Any, Optional


def get_exe_dir() -> str:
    """Получает директорию, где находится исполняемый файл или скрипт."""
    if getattr(sys, 'frozen', False):
        # Если программа собрана в exe (PyInstaller)
        return os.path.dirname(sys.executable)
    else:
        # Если запущена как Python скрипт
        return os.path.dirname(os.path.abspath(__file__))


class ConfigManager:
    """Класс для управления конфигурацией программы."""

    def __init__(self, config_path: Optional[str] = None):
        # Определяем директорию exe файла
        self.exe_dir = get_exe_dir()

        # Путь к конфиг файлу (рядом с exe)
        if config_path is None:
            self.config_path = os.path.join(self.exe_dir, "config.ini")
        else:
            # Если путь относительный, делаем абсолютным относительно exe
            if not os.path.isabs(config_path):
                self.config_path = os.path.join(self.exe_dir, config_path)
            else:
                self.config_path = config_path

        self.config = configparser.ConfigParser()
        self.default_config = self.get_default_config()

    def get_default_config(self) -> Dict[str, Dict[str, Any]]:
        """Возвращает конфигурацию по умолчанию."""
        exe_dir = self.exe_dir

        return {
            'PATHS': {
                'first_playlist': os.path.join(exe_dir, 'playlists', 'playlist.xspf'),
                'second_playlist': os.path.join(exe_dir, 'playlists', 'playlist2.xspf'),
                'diff_playlist': os.path.join(exe_dir, 'playlists', 'diff_playlist.xspf'),
                'new_path': 'C:/path/to/your/files',
                'directory_path': 'C:/path/to/search/in',
            },
            'DIRECTORIES': {
                'playlists': os.path.join(exe_dir, 'playlists'),
                'playlists_edited': os.path.join(exe_dir, 'playlists_edited'),
                'broken_links': os.path.join(exe_dir, 'broken_links'),
            },
            'FILES': {
                'saved_file': os.path.join(exe_dir, 'broken_links', 'broken_links.txt'),
                'xspf_diff': os.path.join(exe_dir, 'broken_links', 'xspf_diff.txt'),
                'not_found': os.path.join(exe_dir, 'broken_links', 'files_not_found.txt'),
            },
            'SETTINGS': {
                'goodbye_msg': 'Вы успешно вышли из программы. Хорошего вам дня!',
                'auto_create_dirs': 'yes',
                'use_relative_paths': 'no',
                'show_debug_info': 'no',
            }
        }

    # def normalize_path(self, path: str) -> str:
    #     """Нормализует путь: делает абсолютным относительно exe директории."""
    #     if not path or not isinstance(path, str):
    #         return path or ''
    #
    #     # Убираем лишние пробелы
    #     path = path.strip()
    #
    #     # Если путь уже абсолютный, нормализуем и возвращаем
    #     if os.path.isabs(path):
    #         normalized = os.path.normpath(path)
    #         return normalized.replace('\\', '/')
    #
    #     # Если путь содержит переменные окружения Windows (%VAR%)
    #     if '%' in path:
    #         # Пытаемся расширить переменные окружения
    #         try:
    #             expanded = os.path.expandvars(path)
    #             if expanded != path:  # Если переменные были расширены
    #                 if os.path.isabs(expanded):
    #                     normalized = os.path.normpath(expanded)
    #                     return normalized.replace('\\', '/')
    #         except:
    #             pass
    #
    #     # Делаем путь абсолютным относительно директории exe
    #     abs_path = os.path.join(self.exe_dir, path)
    #     normalized = os.path.normpath(abs_path)
    #     return normalized.replace('\\', '/')
    def normalize_path(self, path: str) -> str:
        """Нормализует путь: делает абсолютным относительно exe директории."""
        if not path or not isinstance(path, str):
            return path or ''

        # Убираем лишние пробелы
        path = path.strip()

        # ДОБАВИМ ОТЛАДКУ
        print(f"[DEBUG normalize_path] Входной путь: '{path}'")

        # Если путь уже абсолютный, нормализуем и возвращаем
        if os.path.isabs(path):
            normalized = os.path.normpath(path)
            #result = normalized.replace('\\', '/')
            print(f"[DEBUG normalize_path] Абсолютный путь, результат: '{normalized}'")
            #return result
            return normalized

        # Если путь содержит переменные окружения Windows (%VAR%)
        if '%' in path:
            # Пытаемся расширить переменные окружения
            try:
                expanded = os.path.expandvars(path)
                if expanded != path:  # Если переменные были расширены
                    print(f"[DEBUG normalize_path] Расширены переменные: '{path}' -> '{expanded}'")
                    if os.path.isabs(expanded):
                        normalized = os.path.normpath(expanded)
                        #result = normalized.replace('\\', '/')
                        print(f"[DEBUG normalize_path] После расширения, результат: '{normalized}'")
                        # return result
                        return normalized
            except:
                pass

        # Делаем путь абсолютным относительно директории exe
        abs_path = os.path.join(self.exe_dir, path)
        normalized = os.path.normpath(abs_path)
        result = normalized.replace('\\', '/')

        print(f"[DEBUG normalize_path] Сделан абсолютным, результат: '{result}'")
        return result

    def denormalize_path(self, path: str) -> str:
        """Преобразует абсолютный путь в относительный (если он внутри exe директории)."""
        if not path:
            return ''

        try:
            # Пытаемся сделать путь относительным
            rel_path = os.path.relpath(path, self.exe_dir)

            # Проверяем, не выходит ли путь за пределы директории exe
            if not rel_path.startswith('..'):
                # Если путь ведет в текущую директорию ('.'), возвращаем пустую строку
                if rel_path == '.':
                    return ''
                return rel_path.replace('\\', '/')

            # Если путь выходит за пределы директории exe, возвращаем как есть
            return path.replace('\\', '/')

        except ValueError:
            # Может возникнуть на Windows при разных дисках
            return path.replace('\\', '/')

    # def get_path(self, section: str, option: str) -> str:
    #     """Получает путь из конфигурации и нормализует его."""
    #     try:
    #         # Получаем значение из конфига
    #         raw_value = self.config.get(section, option)
    #
    #         # Получаем настройку использования относительных путей
    #         use_relative = self.config.getboolean('SETTINGS', 'use_relative_paths', fallback=False)
    #
    #         if use_relative:
    #             # Если используем относительные пути, просто очищаем
    #             return raw_value.replace('\\', '/').strip()
    #         else:
    #             # Иначе нормализуем (делаем абсолютным)
    #             return self.normalize_path(raw_value)
    #
    #     except (configparser.NoSectionError, configparser.NoOptionError):
    #         # Если параметр не найден, берем значение по умолчанию
    #         default_value = self.default_config.get(section, {}).get(option, '')
    #
    #         # Проверяем настройку использования относительных путей для значения по умолчанию
    #         try:
    #             use_relative = self.config.getboolean('SETTINGS', 'use_relative_paths', fallback=False)
    #         except:
    #             use_relative = False
    #
    #         if use_relative:
    #             return self.denormalize_path(default_value)
    #         else:
    #             return self.normalize_path(default_value)
    def get_path(self, section: str, option: str) -> str:
        """Получает путь из конфигурации и нормализует его."""
        try:
            # Получаем значение из конфига
            raw_value = self.config.get(section, option)

            # ДОБАВИМ ОТЛАДКУ
            print(f"[DEBUG] get_path: section='{section}', option='{option}', raw_value='{raw_value}'")

            # Если это не путь (булевы значения в SETTINGS), возвращаем как есть
            if section == 'SETTINGS':
                # Для SETTINGS возвращаем значение без нормализации
                print(f"[DEBUG] get_path: Это SETTINGS, возвращаю как есть: '{raw_value}'")
                return raw_value

            # Получаем настройку использования относительных путей
            use_relative = False
            try:
                use_relative = self.config.getboolean('SETTINGS', 'use_relative_paths', fallback=False)
            except:
                pass

            print(f"[DEBUG] get_path: use_relative={use_relative}")

            if use_relative:
                # Если используем относительные пути, просто очищаем
                result = raw_value.replace('\\', '/').strip()
                print(f"[DEBUG] get_path: relative result='{result}'")
                return result
            else:
                # Иначе нормализуем (делаем абсолютным)
                result = self.normalize_path(raw_value)
                print(f"[DEBUG] get_path: absolute result='{result}'")
                return result

        except (configparser.NoSectionError, configparser.NoOptionError):
            # Если параметр не найден, берем значение по умолчанию
            default_value = self.default_config.get(section, {}).get(option, '')

            print(f"[DEBUG] get_path: Параметр не найден, использую default='{default_value}'")

            # Проверяем настройку использования относительных путей для значения по умолчанию
            try:
                use_relative = self.config.getboolean('SETTINGS', 'use_relative_paths', fallback=False)
            except:
                use_relative = False

            if section == 'SETTINGS':
                return str(default_value)
            elif use_relative:
                return self.denormalize_path(str(default_value))
            else:
                return self.normalize_path(str(default_value))

    def set_path(self, section: str, option: str, value: str, make_relative: bool = None) -> None:
        """Устанавливает значение в конфигурации."""
        if section not in self.config:
            self.config[section] = {}

        # Определяем, нужно ли сохранять как относительный путь
        if make_relative is None:
            try:
                make_relative = self.config.getboolean('SETTINGS', 'use_relative_paths', fallback=False)
            except:
                make_relative = False

        # Преобразуем значение для сохранения
        if make_relative:
            value_to_save = self.denormalize_path(value)
        else:
            value_to_save = value.replace('\\', '/')

        # Сохраняем
        self.config[section][option] = value_to_save

    def create_default_config(self) -> None:
        """Создает конфигурационный файл с настройками по умолчанию."""
        print("\n" + "=" * 80)
        print("СОЗДАНИЕ КОНФИГУРАЦИОННОГО ФАЙЛА")
        print("=" * 80)

        print(f"\nДиректория программы: {self.exe_dir}")
        print(f"Конфигурационный файл будет создан: {self.config_path}")

        # Создаем конфиг с значениями по умолчанию
        for section, options in self.default_config.items():
            self.config[section] = {}
            for key, value in options.items():
                # Для путей сохраняем как относительные (для читаемости)
                if any(x in key.lower() for x in ['path', 'dir', 'file']):
                    rel_value = self.denormalize_path(str(value))
                    self.config[section][key] = rel_value
                else:
                    self.config[section][key] = str(value)

        # Сохраняем конфиг файл
        try:
            with open(self.config_path, 'w', encoding='utf-8') as configfile:
                self.config.write(configfile)

            print(f"\n[✓] Конфигурационный файл успешно создан!")
            print(f"   Путь: {self.config_path}")

            # Показываем справку по путям
            self.show_path_help()

        except Exception as e:
            print(f"\n[X] Ошибка при создании конфигурационного файла: {e}")
            print(f"   Убедитесь, что у вас есть права на запись в директорию: {self.exe_dir}")

    def show_path_help(self) -> None:
        """Показывает справку по формату путей."""
        print("\n" + "-" * 40)
        print(" СПРАВКА ПО ФОРМАТУ ПУТЕЙ")
        print("-" * 40)

        print("\nВы можете использовать следующие форматы путей:")
        print("\n1. АБСОЛЮТНЫЕ ПУТИ (рекомендуется):")
        print("   • Windows: C:/Users/Имя/Музыка/playlist.xspf")
        print("   • Windows: D:\\Музыка\\Плейлисты\\playlist.xspf")
        print("   • Linux/Mac: /home/user/music/playlist.xspf")

        print("\n2. ОТНОСИТЕЛЬНЫЕ ПУТИ (относительно программы):")
        print("   • playlists/playlist.xspf")
        print("   • ../playlists/playlist.xspf")
        print("   • ./playlist.xspf")

        print("\n3. ПЕРЕМЕННЫЕ ОКРУЖЕНИЯ (только Windows):")
        print("   • %USERPROFILE%/Music/playlist.xspf")
        print("   • %APPDATA%/playlist.xspf")

        print("\n4. СЕТЕВЫЕ ПУТИ (Windows):")
        print("   • //server/share/playlist.xspf")
        print("   • \\\\server\\share\\playlist.xspf")

        print("\n[?] Совет: Используйте абсолютные пути для надежности!")
        print("   Откройте config.ini в блокноте и отредактируйте пути.")

        input("\nНажмите Enter для продолжения...")

    def load_config(self) -> bool:
        """Загружает конфигурацию из файла."""
        # Проверяем существование файла
        if not os.path.exists(self.config_path):
            print(f"\n[!]  Конфигурационный файл не найден: {self.config_path}")
            return False

        try:
            # ВАЖНО: СОЗДАЕМ НОВЫЙ ПУСТОЙ КОНФИГ ПЕРЕД ЧТЕНИЕМ
            self.config = configparser.ConfigParser()

            # Читаем конфиг файл
            self.config.read(self.config_path, encoding='utf-8')

            # Проверяем наличие обязательных секций
            required_sections = ['PATHS', 'DIRECTORIES', 'FILES', 'SETTINGS']
            for section in required_sections:
                if section not in self.config:
                    print(f"[!]  В конфигурационном файле отсутствует секция: [{section}]")
                    # Добавляем недостающие секции со значениями по умолчанию
                    # self.config[section] = self.default_config.get(section, {})
                    if section in self.default_config:
                        self.config[section] = self.default_config[section].copy()

            # Показываем информацию о загрузке (если включена отладка)
            try:
                if self.config.getboolean('SETTINGS', 'show_debug_info', fallback=False):
                    print(f"[✓] Конфигурация загружена из: {self.config_path}")
                    print(f"   Директория программы: {self.exe_dir}")
            except:
                pass

            return True

        except configparser.Error as e:
            print(f"[X] Ошибка при чтении конфигурационного файла: {e}")
            print("   Проверьте синтаксис файла config.ini")
            return False
        except Exception as e:
            print(f"[X] Неожиданная ошибка при загрузке конфигурации: {e}")
            return False

    def save_config(self) -> bool:
        """Сохраняет текущую конфигурацию в файл."""
        try:
            # Создаем директорию для конфиг файла, если её нет
            config_dir = os.path.dirname(self.config_path)
            if config_dir and not os.path.exists(config_dir):
                os.makedirs(config_dir, exist_ok=True)

            # Сохраняем конфиг файл
            with open(self.config_path, 'w', encoding='utf-8') as configfile:
                self.config.write(configfile)

            # Показываем информацию о сохранении (если включена отладка)
            try:
                if self.config.getboolean('SETTINGS', 'show_debug_info', fallback=False):
                    print(f"[✓] Конфигурация сохранена в: {self.config_path}")
            except:
                pass

            return True

        except Exception as e:
            print(f"[X] Ошибка при сохранении конфигурации: {e}")
            return False

    def create_directories(self) -> None:
        """Создает необходимые директории, если их нет."""
        try:
            auto_create = self.config.getboolean('SETTINGS', 'auto_create_dirs', fallback=True)
            if not auto_create:
                return
        except:
            pass

        # Список директорий для создания
        directories_to_create = []

        # Добавляем основные рабочие директории
        for section in ['DIRECTORIES']:
            if section in self.config:
                for key, value in self.config[section].items():
                    if value:  # Проверяем, что значение не пустое
                        # Нормализуем путь
                        dir_path = self.normalize_path(value)
                        directories_to_create.append(dir_path)

        # Добавляем директории из путей к файлам
        for section in ['FILES', 'PATHS']:
            if section in self.config:
                for key, value in self.config[section].items():
                    if value and any(ext in key.lower() for ext in ['.txt', '.xspf', '.log']):
                        # Нормализуем путь
                        file_path = self.normalize_path(value)
                        dir_path = os.path.dirname(file_path)
                        if dir_path:  # Проверяем, что директория не пустая
                            directories_to_create.append(dir_path)

        # Создаем уникальные директории
        unique_dirs = set(directories_to_create)

        # Создаем каждую директорию
        for directory in unique_dirs:
            try:
                if directory and not os.path.exists(directory):
                    os.makedirs(directory, exist_ok=True)
                    # Показываем информацию (если включена отладка)
                    try:
                        if self.config.getboolean('SETTINGS', 'show_debug_info', fallback=False):
                            print(f"[MKDIR] Создана директория: {directory}")
                    except:
                        pass
            except Exception as e:
                print(f"[!]  Не удалось создать директорию {directory}: {e}")

    def edit_config_interactively(self) -> None:
        """Интерактивное редактирование конфигурации."""
        print("\n" + "=" * 40)
        print(" РЕДАКТИРОВАНИЕ КОНФИГУРАЦИИ")
        print("=" * 40)

        while True:
            print("\nДоступные действия:")
            print("1. Изменить конкретный параметр")
            print("2. Показать все параметры")
            print("3. Восстановить значения по умолчанию")
            print("4. Переключить режим отображения путей (абсолютные/относительные)")
            print("5. Показать справку по формату путей")
            print("6. Сохранить и выйти")
            print("7. Выйти без сохранения")

            try:
                action = input("\nВыберите действие (1-7): ").strip()

                if action == '1':
                    self.edit_specific_parameter()
                elif action == '2':
                    self.show_all_parameters()
                elif action == '3':
                    self.restore_defaults()
                elif action == '4':
                    self.toggle_path_mode()
                elif action == '5':
                    self.show_path_help()
                elif action == '6':
                    if self.save_config():
                        print("[✓] Изменения сохранены!")
                    input("\nНажмите Enter для продолжения...")
                    break
                elif action == '7':
                    print("Изменения не сохранены.")
                    # Перезагружаем конфиг из файла
                    self.load_config()
                    input("\nНажмите Enter для продолжения...")
                    break
                else:
                    print("[X] Неверный выбор. Пожалуйста, выберите от 1 до 7.")

            except (KeyboardInterrupt, EOFError):
                print("\nОтмена редактирования.")
                self.load_config()  # Перезагружаем из файла
                break
            except Exception as e:
                print(f"[X] Ошибка: {e}")

    def edit_specific_parameter(self) -> None:
        """Изменение конкретного параметра."""
        print("\n" + "-" * 80)
        print("ИЗМЕНЕНИЕ ПАРАМЕТРА")
        print("-" * 80)

        # Показываем доступные секции
        sections = list(self.config.sections())
        if not sections:
            print("В конфигурации нет секций.")
            return

        print("\nДоступные секции:")
        for i, section in enumerate(sections, 1):
            print(f"{i}. [{section}]")

        try:
            # Выбор секции
            section_choice = input("\nВыберите номер секции (или 0 для отмены): ").strip()
            if section_choice == '0':
                return

            section_idx = int(section_choice) - 1
            if not (0 <= section_idx < len(sections)):
                print("[X] Неверный номер секции.")
                return

            section = sections[section_idx]

            # Показываем параметры в секции
            print(f"\nПараметры в секции [{section}]:")
            keys = list(self.config[section].keys())
            if not keys:
                print("В этой секции нет параметров.")
                return

            for i, key in enumerate(keys, 1):
                value = self.config[section][key]
                print(f"{i}. {key} = {value}")

            # Выбор параметра
            key_choice = input("\nВыберите номер параметра (или 0 для отмены): ").strip()
            if key_choice == '0':
                return

            key_idx = int(key_choice) - 1
            if not (0 <= key_idx < len(keys)):
                print("[X] Неверный номер параметра.")
                return

            key = keys[key_idx]
            old_value = self.config[section][key]

            # Получаем новое значение
            print(f"\nТекущее значение: {old_value}")
            new_value = input(f"Введите новое значение для '{key}' (Enter - оставить без изменений): ").strip()

            if new_value == '':
                print("Значение не изменено.")
                return

            # Устанавливаем новое значение
            self.config[section][key] = new_value
            print(f"[✓] Параметр '{key}' изменен.")

            # Если изменили настройку путей, обновляем режим
            if section == 'SETTINGS' and key == 'use_relative_paths':
                print("\n[!]  Режим отображения путей изменен.")
                print("   Для применения изменений перезагрузите конфигурацию.")

        except ValueError:
            print("[X] Пожалуйста, введите число.")
        except Exception as e:
            print(f"[X] Ошибка: {e}")

    def show_all_parameters(self, show_absolute: bool = None) -> None:
        """Показывает все параметры конфигурации."""
        print("\n" + "=" * 80)
        print("ТЕКУЩАЯ КОНФИГУРАЦИЯ")
        print("=" * 80)

        # Определяем, показывать ли абсолютные пути
        if show_absolute is None:
            try:
                show_absolute = not self.config.getboolean('SETTINGS', 'use_relative_paths', fallback=False)
            except:
                show_absolute = True

        print(f"\nДиректория программы: {self.exe_dir}")
        print(f"Конфигурационный файл: {self.config_path}")
        print(f"Режим отображения путей: {'АБСОЛЮТНЫЕ' if show_absolute else 'ОТНОСИТЕЛЬНЫЕ'}")

        for section in self.config.sections():
            print(f"\n[{section}]")
            for key, value in self.config[section].items():
                # Для путей показываем в выбранном формате
                if any(x in key.lower() for x in ['path', 'dir', 'file']):
                    if show_absolute:
                        abs_value = self.normalize_path(value)
                        print(f"{key} = {abs_value}")
                    else:
                        print(f"{key} = {value}")
                else:
                    print(f"{key} = {value}")

        input("\nНажмите Enter для продолжения...")

    def restore_defaults(self) -> None:
        """Восстанавливает значения по умолчанию."""
        print("\n" + "=" * 40)
        print(" ВОССТАНОВЛЕНИЕ НАСТРОЕК ПО УМОЛЧАНИЮ")
        print("=" * 40)

        confirm = (input(
            "\n[!]  ВНИМАНИЕ: Все ваши настройки будут сброшены к значениям по умолчанию."
            "\nПродолжить? (y/N): ").strip().lower())

        if confirm in ['y', 'yes', 'да']:
            # Заменяем текущую конфигурацию на дефолтную
            self.config = configparser.ConfigParser()
            for section, options in self.default_config.items():
                self.config[section] = {}
                for key, value in options.items():
                    # Сохраняем пути как относительные для читаемости
                    if any(x in key.lower() for x in ['path', 'dir', 'file']):
                        self.config[section][key] = self.denormalize_path(str(value))
                    else:
                        self.config[section][key] = str(value)

            print("\n[✓] Конфигурация сброшена к значениям по умолчанию!")
            print("   Не забудьте сохранить изменения (пункт 6 в меню редактирования).")
        else:
            print("Отмена операции.")

    def toggle_path_mode(self) -> None:
        """Переключает режим отображения путей."""
        try:
            current_mode = self.config.getboolean('SETTINGS', 'use_relative_paths', fallback=False)
            new_mode = not current_mode

            self.config['SETTINGS']['use_relative_paths'] = 'yes' if new_mode else 'no'

            print(f"\n[✓] Режим отображения путей изменен.")
            print(f"   Теперь пути будут отображаться как: {'ОТНОСИТЕЛЬНЫЕ' if new_mode else 'АБСОЛЮТНЫЕ'}")
            print(f"   Изменение вступит в силу после сохранения и перезагрузки конфигурации.")

        except Exception as e:
            print(f"[X] Ошибка при изменении режима: {e}")

    def get_all_settings(self) -> Dict[str, Dict[str, str]]:
        """Возвращает все настройки в виде словаря."""
        result = {}
        for section in self.config.sections():
            result[section] = dict(self.config[section])
        return result

    def check_file_exists(self, section: str, option: str) -> tuple[bool, str]:
        """Проверяет существование файла по указанному параметру."""
        try:
            path = self.get_path(section, option)
            exists = os.path.exists(path)
            return exists, path
        except:
            return False, ''

    def reload_config(self) -> bool:
        """Принудительная перезагрузка конфигурации из файла."""
        return self.load_config()


# Глобальный экземпляр менеджера конфигурации
config_manager = ConfigManager()


# Функции для удобного доступа к конфигурации
def get_config_value(section: str, option: str) -> str:
    """Получить значение из конфигурации."""
    return config_manager.get_path(section, option)


def set_config_value(section: str, option: str, value: str, make_relative: bool = None) -> None:
    """Установить значение в конфигурации."""
    config_manager.set_path(section, option, value, make_relative)


def save_config() -> bool:
    """Сохранить конфигурацию в файл."""
    return config_manager.save_config()


def load_config() -> bool:
    """Загрузить конфигурацию из файла."""
    return config_manager.load_config()


def create_directories() -> None:
    """Создать необходимые директории."""
    config_manager.create_directories()


# Автоматически загружаем конфигурацию при импорте модуля
load_config()
create_directories()
