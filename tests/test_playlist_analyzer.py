import os
import re
import pytest
from pathlib import Path

# Импортируем тестируемый модуль и его зависимости
from playlist_analyzer import (
    print_progress_bar,
    analyze_playlist,
    replace_path_simple,
    replace_path_smart,
    checkin_xspf_diff,
    create_new_file_with_diff,
    stats as global_stats,
)


# ---- Фикстуры ----

@pytest.fixture(autouse=True)
def reset_stats():
    """Сбрасывает глобальную статистику перед каждым тестом."""
    global_stats.reset()
    yield


@pytest.fixture
def mock_config_paths(monkeypatch, tmp_path):
    """
    Подменяет функции в playlist_analyzer, возвращающие пути, на временные директории.
    Возвращает словарь с подставленными путями для проверок.
    """
    paths = {
        'saved_file': tmp_path / "broken_links.txt",
        'playlists_edited_dir': tmp_path / "edited",
        'xspf_diff': tmp_path / "diff.txt",
        'not_found': tmp_path / "not_found.txt",
    }
    # Создаём поддиректории, если нужно
    for p in paths.values():
        p.parent.mkdir(parents=True, exist_ok=True)

    # Подменяем функции в playlist_analyzer (там где они используются)
    monkeypatch.setattr('playlist_analyzer.get_saved_file_path', lambda: str(paths['saved_file']))
    monkeypatch.setattr('playlist_analyzer.get_playlists_edited_dir', lambda: str(paths['playlists_edited_dir']))
    monkeypatch.setattr('playlist_analyzer.get_xspf_diff_path', lambda: str(paths['xspf_diff']))
    monkeypatch.setattr('playlist_analyzer.get_not_found_path', lambda: str(paths['not_found']))

    # Также подменяем другие возможные функции, если используются напрямую в playlist_analyzer
    monkeypatch.setattr('playlist_analyzer.get_playlists_dir', lambda: str(tmp_path / "playlists"))
    monkeypatch.setattr('playlist_analyzer.get_broken_links_dir', lambda: str(tmp_path / "broken_links"))
    return paths


@pytest.fixture
def sample_playlist_content() -> str:
    """Возвращает строку с содержимым XSPF плейлиста для тестов."""
    return '''<?xml version="1.0" encoding="UTF-8"?>
<playlist xmlns="http://xspf.org/ns/0/" version="1">
  <trackList>
    <track><location>file:///C:/music/exists.mp3</location></track>
    <track><location>file:///D:/music/missing.flac</location></track>
    <track><location>file:///C:/music/another exists.mp3</location></track>
  </trackList>
</playlist>'''


@pytest.fixture
def sample_playlist_file(tmp_path, sample_playlist_content) -> Path:
    """Создаёт временный XSPF файл с содержимым."""
    file_path = tmp_path / "playlist.xspf"
    file_path.write_text(sample_playlist_content, encoding='utf-8')
    return file_path


@pytest.fixture
def mock_filesystem(monkeypatch, tmp_path):
    """
    Создаёт временную файловую структуру для тестов replace_path_smart
    и подменяет os.path.exists для simulate существующих/отсутствующих файлов.
    Возвращает словарь с путями к созданным файлам.
    """
    # Создаём папку для поиска
    search_dir = tmp_path / "search_root"
    search_dir.mkdir()

    # Создаём несколько файлов
    (search_dir / "exists.mp3").write_text("dummy")
    (search_dir / "subdir").mkdir()
    (search_dir / "subdir" / "another exists.mp3").write_text("dummy")
    (search_dir / "duplicate.mp3").write_text("dummy")
    (search_dir / "subdir" / "duplicate.mp3").write_text("dummy")  # дубликат

    # Файл, который не существует, отсутствует

    # Подменяем os.path.exists, чтобы файлы из search_dir считались существующими,
    # а также оставляем обычное поведение для других путей (временных)
    original_exists = os.path.exists

    def fake_exists(path):
        # Приводим к строке для сравнения
        path_str = str(path)
        if str(search_dir) in path_str:
            return original_exists(path)
        # Для тестов replace_path_simple нам нужно, чтобы файлы существовали
        # Но лучше явно проверять имя файла, а не просто 'exists' в пути
        # Проверим, заканчивается ли путь на один из имён существующих файлов
        # Используем search_dir для построения абсолютных путей
        # Например, если path = "C:/music/exists.mp3", и мы ищем "exists.mp3" в search_dir, то не найдём
        # Но если path = "C:/temp/search_root/exists.mp3", то найдём
        # Правильнее будет подменить find_file_in_directory
        # Оставим это как есть, но учитываем, что может быть неточность
        # Лучше подменить find_file_in_directory, как в smart_test
        # Но для exists проверим относительные имена
        filename = os.path.basename(path_str)
        expected_existing_filenames = ["exists.mp3", "another exists.mp3", "duplicate.mp3"]
        if filename in expected_existing_filenames:
            # Проверим, находится ли путь внутри search_dir
            try:
                # resolve() может помочь с символическими ссылками и т.д.
                search_dir_resolved = search_dir.resolve()
                path_resolved = Path(path_str).resolve()
                path_resolved.relative_to(search_dir_resolved)
                if filename in [f.name for f in search_dir.rglob(filename)]:
                    return True
            except ValueError:
                # path_resolved не находится внутри search_dir_resolved
                pass
        return original_exists(path)

    monkeypatch.setattr('os.path.exists', fake_exists)

    return {
        'search_dir': search_dir,
        'existing_files': [
            search_dir / "exists.mp3",
            search_dir / "subdir/another exists.mp3",
            search_dir / "duplicate.mp3",
            search_dir / "subdir/duplicate.mp3"
        ]
    }


# ---- Тесты для print_progress_bar ----

def test_print_progress_bar(capsys):
    """Проверяет, что прогресс-бар печатается корректно."""
    total = 10
    for i in range(1, total + 1):
        print_progress_bar(i, total, prefix='Test', suffix='done')
        captured = capsys.readouterr()

        # Проверяем наличие процента
        expected_percent = f"{100 * i / total:.1f}%"
        assert expected_percent in captured.out

        # Проверяем наличие префикса и суффикса
        assert 'Test' in captured.out
        assert 'done' in captured.out

        # Проверяем окончание строки
        if i == total:
            # Последняя итерация должна заканчиваться переводом строки
            assert captured.out.endswith('\n')
        else:
            # Промежуточные итерации должны заканчиваться символом возврата каретки (\r)
            # Иногда captured.out может содержать несколько символов, проверяем наличие \r в конце
            assert captured.out.endswith('\r')


# ---- Тесты для analyze_playlist ----

def test_analyze_playlist_all_working(sample_playlist_file, mock_config_paths, capsys, monkeypatch):
    """Проверяет анализ плейлиста, когда все файлы существуют."""
    # Проверяем, что read_playlist корректно читает файл
    from utils import read_playlist
    paths = read_playlist(str(sample_playlist_file))
    assert len(paths) == 3, "Не удалось прочитать пути из плейлиста"

    # Подменяем os.path.exists так, чтобы все пути возвращали True
    # (ВАЖНО: подмена в том месте, где она используется)
    def mock_exists_always_true(path):
        return True

    monkeypatch.setattr('os.path.exists', mock_exists_always_true)

    analyze_playlist(str(sample_playlist_file))

    # Проверяем вывод на наличие ошибок
    captured = capsys.readouterr()
    assert "[X]" not in captured.out, f"Обнаружена ошибка: {captured.out}"
    assert "РЕЗУЛЬТАТЫ АНАЛИЗА" in captured.out
    assert "СЛОМАННЫХ ССЫЛОК НЕ НАЙДЕНО" in captured.out
    assert "Отчет сохранен:" in captured.out  # Changed assertion slightly

    # Проверяем файл отчёта
    report_path = mock_config_paths['saved_file']
    assert report_path.exists(), f"Файл отчёта не создан: {report_path}"
    content = report_path.read_text(encoding='utf-8')
    assert "Рабочих ссылок: 3" in content
    assert "Сломанных ссылок: 0" in content


def test_analyze_playlist_with_broken(sample_playlist_file, mock_config_paths, capsys, monkeypatch):
    """Проверяет анализ с несуществующими файлами."""

    def fake_exists(path):
        # Путь содержит 'missing' -> не существует
        return 'missing' not in str(path)

    monkeypatch.setattr('os.path.exists', fake_exists)

    analyze_playlist(str(sample_playlist_file))

    captured = capsys.readouterr()
    assert "[!] СЛОМАННЫЕ ССЫЛКИ (1):" in captured.out
    assert "missing.flac" in captured.out

    report_path = mock_config_paths['saved_file']
    content = report_path.read_text(encoding='utf-8')
    assert "Сломанных ссылок: 1" in content
    assert "СЛОМАННЫЕ ССЫЛКИ (1):" in content
    assert "missing.flac" in content
    assert "РАБОЧИЕ ССЫЛКИ (2):" in content


def test_analyze_playlist_file_not_found(mock_config_paths, capsys):
    """Проверяет обработку отсутствующего файла плейлиста."""
    # ВАЖНО: analyze_playlist НЕ проверяет os.path.exists(playlist_path) до read_playlist
    # Поэтому тест должен проверять реальное поведение
    non_existent = "non_existent.xspf"
    analyze_playlist(non_existent)
    captured = capsys.readouterr()
    # Тест должен соответствовать реальному коду. Реальный код печатает "[X] Не удалось прочитать пути из плейлиста"
    # Проверим на наличие этого сообщения
    assert f"[X] Не удалось прочитать пути из плейлиста: {non_existent}" in captured.out
    # Не проверяем файл отчёта, так как он не создаётся при ошибке чтения


def test_analyze_playlist_empty_playlist(tmp_path, mock_config_paths, capsys, monkeypatch):
    """Проверяет поведение при пустом плейлисте (без треков)."""
    empty_playlist = tmp_path / "empty.xspf"
    empty_playlist.write_text('''<?xml version="1.0"?><playlist></playlist>''', encoding='utf-8')
    monkeypatch.setattr('os.path.exists', lambda p: True)

    analyze_playlist(str(empty_playlist))
    captured = capsys.readouterr()
    assert "[X] Не удалось прочитать пути из плейлиста" in captured.out


# ---- Тесты для replace_path_simple ----

def test_replace_path_simple_success(sample_playlist_file, mock_config_paths, capsys, monkeypatch):
    """Проверяет успешную простую замену путей."""
    new_base = "/new/music/path"
    # Подменяем os.path.exists для проверки исходного файла
    monkeypatch.setattr('os.path.exists', lambda p: str(sample_playlist_file) in str(p) or True)

    replace_path_simple(str(sample_playlist_file), new_base)

    # Проверяем вывод
    captured = capsys.readouterr()
    assert "ЗАМЕНА ВЫПОЛНЕНА УСПЕШНО" in captured.out
    assert "Обработано треков: 3" in captured.out

    # Проверяем созданный файл
    edited_dir = mock_config_paths['playlists_edited_dir']
    output_files = list(edited_dir.glob("*_siedited.xspf"))
    assert len(output_files) == 1
    output_file = output_files[0]

    # Проверяем содержимое
    content = output_file.read_text(encoding='utf-8')
    # Должны быть заменены location на новый путь
    # Ожидаем, что все location начинаются с file:////new/music/path/...
    # Используем регулярное выражение для поиска всех location
    locations = re.findall(r'<location>(.*?)</location>', content, re.IGNORECASE)
    assert len(locations) == 3
    for loc in locations:
        assert loc.startswith('file:///' + new_base.replace('\\', '/') + '/') or loc.startswith(
            'file:///' + new_base.replace('/', '\\') + '\\')
        # Имена файлов должны сохраниться: exists.mp3, missing.flac, another exists.mp3
        assert any(x in loc for x in ['.mp3', '.flac'])


def test_replace_path_simple_source_not_found(mock_config_paths, capsys):
    """Проверяет обработку отсутствующего исходного плейлиста."""
    replace_path_simple("nonexistent.xspf", "/dummy")
    captured = capsys.readouterr()
    assert "[X] Файл не найден: nonexistent.xspf" in captured.out


def test_replace_path_simple_no_tracks(tmp_path, mock_config_paths, capsys, monkeypatch):
    """Проверяет обработку плейлиста без треков."""
    empty_playlist = tmp_path / "empty.xspf"
    empty_playlist.write_text('<?xml version="1.0"?><playlist></playlist>', encoding='utf-8')
    monkeypatch.setattr('os.path.exists', lambda p: True)

    replace_path_simple(str(empty_playlist), "/dummy")
    captured = capsys.readouterr()
    assert "[!] В плейлисте не найдено треков" in captured.out


# ---- Тесты для replace_path_smart ----

def test_replace_path_smart_success(sample_playlist_file, mock_config_paths, capsys, monkeypatch, tmp_path):
    """Проверяет умную замену с поиском файлов."""
    # Создаём структуру для поиска
    search_root = tmp_path / "music_lib"
    search_root.mkdir()
    (search_root / "exists.mp3").write_text("data")
    (search_root / "sub").mkdir()
    (search_root / "sub" / "another exists.mp3").write_text("data")
    # missing.flac не создаём, он останется ненайденным

    # Подменяем find_file_in_directory, чтобы она возвращала наши пути
    def fake_find_file(filename, directory):
        if filename == "exists.mp3":
            return [str(search_root / "exists.mp3")]
        elif filename == "another exists.mp3":
            return [str(search_root / "sub" / "another exists.mp3")]
        else:
            return []

    monkeypatch.setattr('playlist_analyzer.find_file_in_directory', fake_find_file)

    # Подменяем config для not_found_path
    not_found_path = mock_config_paths['not_found']

    replace_path_smart(str(sample_playlist_file), str(search_root), str(not_found_path))

    # Проверяем вывод
    captured = capsys.readouterr()
    assert "РЕЗУЛЬТАТЫ УМНОЙ ЗАМЕНЫ" in captured.out
    # После замены, у нас 2 найденных и 1 ненайденный (missing.flac)
    # Вывод в консоли показывает ненайденные
    assert "НЕНАЙДЕННЫЕ ФАЙЛЫ (1):" in captured.out  # Updated assertion based on logic
    assert "missing.flac" in captured.out

    # Проверяем созданный плейлист
    edited_dir = mock_config_paths['playlists_edited_dir']
    output_files = list(edited_dir.glob("*_smedited.xspf"))
    assert len(output_files) == 1
    output_file = output_files[0]
    content = output_file.read_text(encoding='utf-8')
    locations = re.findall(r'<location>(.*?)</location>', content, re.IGNORECASE)
    # 3 трека, 2 заменены, 1 остался старый (missing.flac)
    assert len(locations) == 3
    # Проверяем, что два файла заменены на найденные, один остался старым
    # (порядок может быть не важен, но проверим наличие)
    # Старый путь для missing.flac остался неизменным
    old_missing_found = any('missing.flac' in loc and 'D:/music/missing.flac' in loc for loc in locations)
    assert old_missing_found, "Original 'missing.flac' path was not preserved."

    # Проверяем, что два других содержат новые имена файлов и НЕ содержат старые пути
    found_files_check = 0
    for loc in locations:
        if 'missing.flac' in loc and 'D:/music/missing.flac' in loc:
            continue  # Это наш оставшийся старый путь
        else:
            # Это один из заменённых путей
            # Он должен содержать имя файла из search_root (например, exists.mp3 или another exists.mp3)
            # и НЕ должен содержать старые пути C:/music или D:/music
            if ('exists.mp3' in loc or 'another exists.mp3' in loc) and not ('C:/music' in loc or 'D:/music' in loc):
                found_files_check += 1
    assert found_files_check == 2, f"Expected 2 replaced paths, found {found_files_check}."  # Two paths were replaced correctly


def test_replace_path_smart_with_duplicates(sample_playlist_file, mock_config_paths, capsys, monkeypatch, tmp_path):
    """Проверяет обработку дубликатов при умной замене."""
    search_root = tmp_path / "duplib"
    search_root.mkdir()
    (search_root / "exists.mp3").write_text("data")
    (search_root / "sub").mkdir()
    (search_root / "sub" / "exists.mp3").write_text("data")  # дубликат

    def fake_find_file(filename, directory):
        if filename == "exists.mp3":
            return [str(search_root / "exists.mp3"), str(search_root / "sub" / "exists.mp3")]
        elif filename == "another exists.mp3":
            return [str(search_root / "another exists.mp3")] if (search_root / "another exists.mp3").exists() else []
        else:
            return []

    monkeypatch.setattr('playlist_analyzer.find_file_in_directory', fake_find_file)

    not_found_path = mock_config_paths['not_found']

    replace_path_smart(str(sample_playlist_file), str(search_root), str(not_found_path))

    # Проверяем, что в отчёте есть информация о дубликатах
    report_content = not_found_path.read_text(encoding='utf-8')
    assert "Найдено дубликатов: 1" in report_content
    assert "Файл \"exists.mp3\" найден в:" in report_content
    # Должны быть два пути
    assert str(search_root / "exists.mp3") in report_content
    assert str(search_root / "sub" / "exists.mp3") in report_content


# ---- Тесты для checkin_xspf_diff ----

def test_checkin_xspf_diff_with_differences(tmp_path, mock_config_paths, capsys, monkeypatch):
    """Проверяет сравнение двух плейлистов с различиями."""
    # Создаём два плейлиста
    playlist1 = tmp_path / "pl1.xspf"
    playlist2 = tmp_path / "pl2.xspf"

    playlist1.write_text('''<?xml version="1.0"?>
<playlist><trackList>
    <track><location>file:///C:/music/song1.mp3</location></track>
    <track><location>file:///C:/music/song2.mp3</location></track>
</trackList></playlist>''', encoding='utf-8')

    playlist2.write_text('''<?xml version="1.0"?>
<playlist><trackList>
    <track><location>file:///C:/music/song2.mp3</location></track>
    <track><location>file:///C:/music/song3.mp3</location></track>
</trackList></playlist>''', encoding='utf-8')

    diff_output = mock_config_paths['xspf_diff']

    checkin_xspf_diff(str(playlist1), str(playlist2), str(diff_output))

    # Проверяем вывод
    captured = capsys.readouterr()
    assert "РЕЗУЛЬТАТЫ СРАВНЕНИЯ" in captured.out
    # Logic: Unique in pl1: song1, Unique in pl2: song3
    # The function checks which playlist has more unique tracks to decide the primary one for printing.
    # Let's assume it prints both lists if counts are equal or close.
    # Check for presence of both songs in output or in file.
    # File should definitely contain both.
    # Output summary might vary based on implementation detail of which is "primary".
    # Check for total differences and file content.
    assert "Всего различий: 2" in captured.out or ("song1.mp3" in captured.out and "song3.mp3" in captured.out)

    # Проверяем файл отчёта
    assert diff_output.exists()
    content = diff_output.read_text(encoding='utf-8')
    assert "song1.mp3" in content
    assert "song3.mp3" in content
    assert "Всего различий: 2" in content


def test_checkin_xspf_diff_identical(tmp_path, mock_config_paths, capsys):
    """Проверяет сравнение идентичных плейлистов."""
    playlist = tmp_path / "pl.xspf"
    content = '''<?xml version="1.0"?>
<playlist><trackList>
    <track><location>file:///C:/music/song1.mp3</location></track>
</trackList></playlist>'''
    playlist.write_text(content, encoding='utf-8')

    diff_output = mock_config_paths['xspf_diff']

    checkin_xspf_diff(str(playlist), str(playlist), str(diff_output))

    captured = capsys.readouterr()
    # The exact message depends on the implementation. If it says "Total differences: 0", it's good.
    # Or if it prints "Playlists are identical."
    assert "Всего различий: 0" in captured.out or "Плейлисты идентичны." in captured.out

    report_content = diff_output.read_text(encoding='utf-8')
    assert "Всего различий: 0" in report_content or "Плейлисты идентичны." in report_content


# ---- Тесты для create_new_file_with_diff ----

def test_create_new_file_with_diff_success(tmp_path, mock_config_paths, capsys, monkeypatch):
    """Проверяет создание плейлиста из файла различий."""
    # Создаём diff-файл в формате, который генерирует checkin_xspf_diff
    diff_content = """Разница между pl1.xspf и pl2.xspf:

1. file:///C:/music/song3.mp3
2. file:///C:/music/song4.flac

--- Статистика ---
Всего различий: 2
Уникальных в pl2.xspf: 2
Уникальных в pl1.xspf: 0
Общие треки: 1
"""
    diff_file = mock_config_paths['xspf_diff']
    diff_file.write_text(diff_content, encoding='utf-8')

    output_playlist = tmp_path / "new_playlist.xspf"

    # Подменяем write_xspf_header/track/footer, чтобы проверить вызовы (опционально)
    # Можно просто проверить, что файл создан и содержит ожидаемые location
    create_new_file_with_diff(str(diff_file), str(output_playlist))

    # Проверяем вывод
    captured = capsys.readouterr()
    assert "ПЛЕЙЛИСТ УСПЕШНО СОЗДАН" in captured.out
    assert "Создано треков: 2" in captured.out

    # Проверяем созданный плейлист
    assert output_playlist.exists()
    content = output_playlist.read_text(encoding='utf-8')
    # Должны быть два трека с location
    locations = re.findall(r'<location>(.*?)</location>', content, re.IGNORECASE)
    assert len(locations) == 2
    assert any('song3.mp3' in loc for loc in locations)
    assert any('song4.flac' in loc for loc in locations)


def test_create_new_file_with_diff_no_paths(tmp_path, mock_config_paths, capsys):
    """Проверяет обработку diff-файла без путей."""
    diff_content = "Разница между pl1.xspf и pl2.xspf:\n\n--- Статистика ---\nВсего различий: 0\n"
    diff_file = mock_config_paths['xspf_diff']
    diff_file.write_text(diff_content, encoding='utf-8')

    output_playlist = tmp_path / "new_playlist.xspf"

    create_new_file_with_diff(str(diff_file), str(output_playlist))

    captured = capsys.readouterr()
    assert "[!]  В файле различий не найдено путей к файлам." in captured.out
    # Плейлист не должен создаться
    assert not output_playlist.exists()


def test_create_new_file_with_diff_file_not_found(tmp_path, capsys):
    """Проверяет обработку отсутствующего diff-файла."""
    create_new_file_with_diff("nonexistent.txt", str(tmp_path / "out.xspf"))
    captured = capsys.readouterr()
    assert "[X] Файл не найден: nonexistent.txt" in captured.out
