import pytest

from src.aeroplane import Aeroplane
from src.utils import (
    filter_aeroplanes,
    get_aeroplanes_by_altitude,
    get_top_aeroplanes,
    print_aeroplanes,
    sort_aeroplanes,
)


@pytest.fixture
def planes():
    """Создание списка тестовых самолётов."""
    return [
        Aeroplane("TEST1", "Russia", 250, 10000),
        Aeroplane("TEST2", "France", 200, 12000),
        Aeroplane("TEST3", "Russia", 300, 8000),
        Aeroplane("TEST4", "Germany", 150, 5000),
        Aeroplane("TEST5", "Spain", None, None),
    ]


def test_filter_by_country(planes):
    """Фильтрация по одной стране."""
    result = filter_aeroplanes(planes, ["Russia"])

    assert len(result) == 2
    assert all(plane.origin_country == "Russia" for plane in result)


def test_filter_multiple_countries(planes):
    """Фильтрация по нескольким странам."""
    result = filter_aeroplanes(
        planes,
        ["Russia", "France"],
    )

    assert len(result) == 3


def test_filter_case_insensitive(planes):
    """Фильтрация без учёта регистра."""
    result = filter_aeroplanes(
        planes,
        ["rUsSiA"],
    )

    assert len(result) == 2


def test_filter_extra_spaces(planes):
    """Обработка лишних пробелов."""
    result = filter_aeroplanes(
        planes,
        ["  France  "],
    )

    assert len(result) == 1
    assert result[0].callsign == "TEST2"


def test_filter_no_matches(planes):
    """Отсутствие подходящих самолётов."""
    assert (
        filter_aeroplanes(
            planes,
            ["Japan"],
        )
        == []
    )


@pytest.mark.parametrize("countries", [[], [""], ["   "]])
def test_filter_empty_countries(planes, countries):
    """Отсутствие критериев фильтрации."""
    result = filter_aeroplanes(planes, countries)

    assert result == planes
    assert result is not planes


def test_filter_empty_planes():
    """Фильтрация пустого списка."""
    assert filter_aeroplanes([], ["Russia"]) == []


def test_altitude_range(planes):
    """Фильтрация по диапазону высот."""
    result = get_aeroplanes_by_altitude(
        planes,
        8000,
        12000,
    )

    assert len(result) == 3

    assert all(8000 <= plane.altitude <= 12000 for plane in result)


def test_altitude_range_boundaries(planes):
    """Проверка включения границ диапазона."""
    result = get_aeroplanes_by_altitude(
        planes,
        10000,
        10000,
    )

    assert len(result) == 1
    assert result[0].callsign == "TEST1"


def test_altitude_range_no_matches(planes):
    """Отсутствие самолётов в диапазоне."""
    result = get_aeroplanes_by_altitude(
        planes,
        20000,
        30000,
    )

    assert result == []


def test_invalid_altitude_range(planes):
    """Некорректный диапазон высот."""
    with pytest.raises(
        ValueError,
        match="Минимальная высота",
    ):
        get_aeroplanes_by_altitude(
            planes,
            12000,
            5000,
        )


def test_altitude_range_missing_values(planes):
    """Исключение самолётов без данных о высоте."""
    result = get_aeroplanes_by_altitude(
        planes,
        0,
        20000,
    )

    assert len(result) == 4

    assert all(plane.altitude is not None for plane in result)


def test_altitude_range_empty_list():
    """Фильтрация пустого списка по высоте."""
    assert (
        get_aeroplanes_by_altitude(
            [],
            0,
            10000,
        )
        == []
    )


def test_sort_by_altitude(planes):
    """Сортировка по высоте по убыванию."""
    result = sort_aeroplanes(
        planes,
        by="altitude",
    )

    assert [plane.altitude for plane in result] == [
        12000,
        10000,
        8000,
        5000,
        None,
    ]


def test_sort_by_velocity(planes):
    """Сортировка по скорости по убыванию."""
    result = sort_aeroplanes(
        planes,
        by="velocity",
    )

    assert [plane.velocity for plane in result] == [
        300,
        250,
        200,
        150,
        None,
    ]


def test_default_sorting(planes):
    """Сортировка по высоте по умолчанию."""
    result = sort_aeroplanes(planes)

    assert result[0].callsign == "TEST2"


def test_sort_does_not_modify_original(planes):
    """Исходный список не должен изменяться."""
    original = planes.copy()

    sort_aeroplanes(planes)

    assert planes == original


def test_sort_invalid_parameter(planes):
    """Некорректный параметр сортировки."""
    with pytest.raises(
        ValueError,
        match="Неизвестный параметр",
    ):
        sort_aeroplanes(
            planes,
            by="unknown",
        )


def test_sort_empty_list():
    """Сортировка пустого списка."""
    assert sort_aeroplanes([]) == []


def test_top_by_altitude(planes):
    """Получение топ 3 по высоте."""
    result = get_top_aeroplanes(
        planes,
        3,
        by="altitude",
    )

    assert len(result) == 3

    assert [plane.callsign for plane in result] == [
        "TEST2",
        "TEST1",
        "TEST3",
    ]


def test_top_by_velocity(planes):
    """Получение топ 2 по скорости."""
    result = get_top_aeroplanes(
        planes,
        2,
        by="velocity",
    )

    assert len(result) == 2

    assert result[0].callsign == "TEST3"
    assert result[1].callsign == "TEST1"


def test_top_default_sorting(planes):
    """Топ по высоте по умолчанию."""
    result = get_top_aeroplanes(planes, 1)

    assert result[0].callsign == "TEST2"


def test_top_more_than_available(planes):
    """Запрошено больше самолётов, чем имеется."""
    result = get_top_aeroplanes(
        planes,
        100,
    )

    assert len(result) == len(planes)


@pytest.mark.parametrize("top_n", [0, -1, -100])
def test_invalid_top_n(planes, top_n):
    """Некорректное количество самолётов."""
    with pytest.raises(
        ValueError,
        match="Количество должно быть больше нуля",
    ):
        get_top_aeroplanes(
            planes,
            top_n,
        )


def test_top_invalid_sort_parameter(planes):
    """Некорректный параметр сортировки топа."""
    with pytest.raises(ValueError):
        get_top_aeroplanes(
            planes,
            3,
            by="unknown",
        )


def test_top_empty_list():
    """Получение топа из пустого списка."""
    assert get_top_aeroplanes([], 5) == []


def test_print_aeroplanes(planes, capsys):
    """Проверка человекочитаемого вывода."""
    print_aeroplanes(planes[:2])

    captured = capsys.readouterr()

    assert "Количество самолётов: 2" in captured.out
    assert "Самолёт №1" in captured.out
    assert "Самолёт №2" in captured.out
    assert "TEST1" in captured.out
    assert "TEST2" in captured.out
    assert "Russia" in captured.out
    assert "France" in captured.out


def test_print_empty_list(capsys):
    """Вывод при отсутствии самолётов."""
    print_aeroplanes([])

    captured = capsys.readouterr()

    assert "Самолёты не найдены." in captured.out


def test_print_missing_values(planes, capsys):
    """Вывод при отсутствии скорости и высоты."""
    print_aeroplanes([planes[4]])

    captured = capsys.readouterr()

    assert "TEST5" in captured.out
    assert "Высота: Нет данных" in captured.out
    assert "Скорость: Нет данных" in captured.out
