from unittest.mock import Mock, patch

import pytest
import requests

from main import (
    load_aeroplanes,
    print_menu,
    print_statistics,
    user_interaction,
)
from src.aeroplane import Aeroplane
from src.api import BaseAPI
from src.storage import JSONSaver


@pytest.fixture
def api():
    """Имитация внешнего API."""
    return Mock(spec=BaseAPI)


@pytest.fixture
def planes():
    """Создание тестовых самолётов."""
    return [
        Aeroplane("TEST1", "Russia", 250, 10000),
        Aeroplane("TEST2", "France", 200, 12000),
        Aeroplane("TEST3", "Russia", 300, 8000),
    ]


@pytest.fixture
def storage(tmp_path, planes):
    """Создание временного хранилища."""
    saver = JSONSaver(tmp_path / "airplanes.json")
    saver.save_all(planes)
    return saver


@pytest.fixture
def raw_data():
    """Имитация ответа OpenSky."""
    return [
        [
            "abc123",
            "TEST123",
            "Spain",
            None,
            None,
            30.0,
            60.0,
            10000,
            False,
            250,
        ]
    ]


def run_menu(api, storage, commands):
    """Запуск меню с заданными командами."""
    with patch("builtins.input", side_effect=commands):
        user_interaction(api, storage)


def test_print_menu(capsys):
    """Проверка отображения меню."""
    print_menu()

    output = capsys.readouterr().out

    assert "AIRPLANES TRACKER" in output
    assert "1. Загрузить самолёты" in output
    assert "3. Топ N по высоте" in output
    assert "4. Топ N по скорости" in output
    assert "5. Фильтр по стране регистрации" in output
    assert "0. Выход" in output


def test_load_aeroplanes(api, storage, raw_data, capsys):
    """Проверка загрузки и сохранения данных."""
    api.get_aeroplanes.return_value = raw_data

    with patch("builtins.input", return_value="Spain"):
        load_aeroplanes(api, storage)

    api.get_aeroplanes.assert_called_once_with("Spain")

    result = storage.get_aeroplanes()

    assert len(result) == 1
    assert result[0].callsign == "TEST123"
    assert result[0].origin_country == "Spain"

    output = capsys.readouterr().out

    assert "Получено самолётов: 1" in output
    assert "Данные сохранены в JSON" in output


def test_load_empty_data(api, storage, capsys):
    """Загрузка пустого списка самолётов."""
    api.get_aeroplanes.return_value = []

    with patch("builtins.input", return_value="Spain"):
        load_aeroplanes(api, storage)

    assert storage.get_aeroplanes() == []

    output = capsys.readouterr().out

    assert "Получено самолётов: 0" in output


def test_statistics(planes, capsys):
    """Проверка расчёта статистики."""
    print_statistics(planes)

    output = capsys.readouterr().out

    assert "Всего самолётов: 3" in output
    assert "Количество известных стран: 2" in output
    assert "Средняя высота: 10000.00 м" in output
    assert "Максимальная высота: 12000.00 м" in output
    assert "Средняя скорость: 250.00 м/с" in output
    assert "Максимальная скорость: 300.00 м/с" in output


def test_empty_statistics(capsys):
    """Статистика при отсутствии самолётов."""
    print_statistics([])

    output = capsys.readouterr().out

    assert "Нет данных для статистики" in output


def test_statistics_missing_values(capsys):
    """Статистика при отсутствии числовых данных."""
    planes = [Aeroplane("TEST", "Unknown", None, None)]

    print_statistics(planes)

    output = capsys.readouterr().out

    assert "Всего самолётов: 1" in output
    assert "Количество известных стран: 0" in output
    assert "Средняя высота" not in output
    assert "Средняя скорость" not in output


def test_menu_exit(api, storage, capsys):
    """Корректный выход из программы."""
    run_menu(api, storage, ["0"])

    output = capsys.readouterr().out

    assert "Программа завершена" in output


def test_menu_load(api, storage, raw_data, capsys):
    """Загрузка самолётов через меню."""
    api.get_aeroplanes.return_value = raw_data

    run_menu(api, storage, ["1", "Spain", "0"])

    assert len(storage.get_aeroplanes()) == 1

    output = capsys.readouterr().out

    assert "Получено самолётов: 1" in output


def test_menu_show_saved(api, storage, capsys):
    """Просмотр сохранённых самолётов."""
    run_menu(api, storage, ["2", "0"])

    output = capsys.readouterr().out

    assert "TEST1" in output
    assert "TEST2" in output
    assert "TEST3" in output
    assert "Всего сохранено: 3" in output


def test_menu_top_altitude(api, storage, capsys):
    """Топ самолётов по высоте."""
    run_menu(api, storage, ["3", "2", "0"])

    output = capsys.readouterr().out

    assert "TEST2" in output
    assert "TEST1" in output
    assert "TEST3" not in output

    assert output.index("TEST2") < output.index("TEST1")


def test_menu_top_velocity(api, storage, capsys):
    """Топ самолётов по скорости."""
    run_menu(api, storage, ["4", "2", "0"])

    output = capsys.readouterr().out

    assert "TEST3" in output
    assert "TEST1" in output
    assert "TEST2" not in output

    assert output.index("TEST3") < output.index("TEST1")


def test_menu_filter_country(api, storage, capsys):
    """Фильтрация по стране регистрации."""
    run_menu(api, storage, ["5", "Russia", "0"])

    output = capsys.readouterr().out

    assert "TEST1" in output
    assert "TEST3" in output
    assert "TEST2" not in output


def test_menu_filter_multiple_countries(api, storage, capsys):
    """Фильтрация по нескольким странам."""
    run_menu(
        api,
        storage,
        ["5", "Russia, France", "0"],
    )

    output = capsys.readouterr().out

    assert "Количество самолётов: 3" in output


def test_menu_filter_altitude(api, storage, capsys):
    """Фильтрация по диапазону высот."""
    run_menu(
        api,
        storage,
        ["6", "9000", "12000", "0"],
    )

    output = capsys.readouterr().out

    assert "TEST1" in output
    assert "TEST2" in output
    assert "TEST3" not in output


def test_menu_delete(api, storage, capsys):
    """Удаление самолёта через меню."""
    run_menu(api, storage, ["7", "test1", "0"])

    result = storage.get_aeroplanes()

    assert len(result) == 2

    assert all(plane.callsign != "TEST1" for plane in result)

    output = capsys.readouterr().out

    assert "Удалено записей: 1" in output


def test_menu_delete_missing(api, storage, capsys):
    """Удаление отсутствующего самолёта."""
    run_menu(api, storage, ["7", "UNKNOWN", "0"])

    assert len(storage.get_aeroplanes()) == 3

    output = capsys.readouterr().out

    assert "Самолёт не найден" in output


def test_menu_statistics(api, storage, capsys):
    """Вызов статистики через меню."""
    run_menu(api, storage, ["8", "0"])

    output = capsys.readouterr().out

    assert "Всего самолётов: 3" in output
    assert "Средняя высота: 10000.00" in output


def test_menu_unknown_command(api, storage, capsys):
    """Обработка неизвестной команды."""
    run_menu(api, storage, ["99", "0"])

    output = capsys.readouterr().out

    assert "Неизвестная команда" in output


@pytest.mark.parametrize("value", ["abc", "USA", "2.5", ""])
def test_menu_invalid_top_n(api, storage, capsys, value):
    """Обработка нецелого значения топ N."""
    run_menu(api, storage, ["3", value, "0"])

    output = capsys.readouterr().out

    assert "необходимо ввести целое число" in output
    assert "Программа завершена" in output


@pytest.mark.parametrize("value", ["0", "-5"])
def test_menu_negative_top_n(api, storage, capsys, value):
    """Обработка неположительного количества."""
    run_menu(api, storage, ["3", value, "0"])

    output = capsys.readouterr().out

    assert "Количество должно быть больше нуля" in output


def test_menu_invalid_altitude_range(api, storage, capsys):
    """Минимальная высота больше максимальной."""
    run_menu(
        api,
        storage,
        ["6", "12000", "5000", "0"],
    )

    output = capsys.readouterr().out

    assert "Минимальная высота больше максимальной" in output


@pytest.mark.parametrize("value", ["nan", "inf", "-inf"])
def test_menu_nonfinite_altitude(api, storage, capsys, value):
    """Обработка неконечных значений высоты."""
    run_menu(
        api,
        storage,
        ["6", value, "12000", "0"],
    )

    output = capsys.readouterr().out

    assert "Высота должна быть конечным числом" in output


def test_menu_invalid_altitude_input(api, storage, capsys):
    """Обработка текстового значения высоты."""
    run_menu(api, storage, ["6", "abc", "0"])

    output = capsys.readouterr().out

    assert "Ошибка:" in output
    assert "Программа завершена" in output


@pytest.mark.parametrize(
    "error",
    [
        requests.ConnectionError("Connection failed"),
        requests.Timeout("Timeout"),
        requests.HTTPError("HTTP 500"),
    ],
)
def test_menu_api_error(api, storage, capsys, error):
    """Обработка сетевых ошибок."""
    api.get_aeroplanes.side_effect = error

    run_menu(api, storage, ["1", "Spain", "0"])

    output = capsys.readouterr().out

    assert "Ошибка подключения к API" in output
    assert "Программа завершена" in output

    # Старые данные не должны исчезнуть.
    assert len(storage.get_aeroplanes()) == 3


def test_menu_value_error(api, storage, capsys):
    """Обработка ошибки получения страны."""
    api.get_aeroplanes.side_effect = ValueError("Страна не найдена")

    run_menu(api, storage, ["1", "Unknown", "0"])

    output = capsys.readouterr().out

    assert "Страна не найдена" in output
    assert len(storage.get_aeroplanes()) == 3


def test_menu_storage_error(api, capsys):
    """Обработка ошибки хранилища."""
    storage = Mock(spec=JSONSaver)

    storage.get_aeroplanes.side_effect = OSError("File error")

    run_menu(api, storage, ["2", "0"])

    output = capsys.readouterr().out

    assert "Ошибка:" in output
    assert "File error" in output
    assert "Программа завершена" in output


def test_menu_empty_storage(api, storage, capsys):
    """Просмотр пустого хранилища."""
    storage.save_all([])

    run_menu(api, storage, ["2", "0"])

    output = capsys.readouterr().out

    assert "Самолёты не найдены" in output
    assert "Всего сохранено: 0" in output
