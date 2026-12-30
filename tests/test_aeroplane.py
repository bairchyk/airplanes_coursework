import pytest

from src.aeroplane import Aeroplane


@pytest.fixture
def plane():
    """Создание тестового самолёта."""
    return Aeroplane("TEST123", "Russia", 250, 10000)


def test_create_aeroplane(plane):
    """Проверка создания объекта."""
    assert plane.callsign == "TEST123"
    assert plane.origin_country == "Russia"
    assert plane.velocity == 250
    assert plane.altitude == 10000


def test_strip_callsign():
    """Удаление лишних пробелов."""
    plane = Aeroplane(" TEST123 ", " Russia ", 250, 10000)

    assert plane.callsign == "TEST123"
    assert plane.origin_country == "Russia"


@pytest.mark.parametrize("value", [None, "", "   ", 123])
def test_invalid_callsign(value):
    """Проверка некорректного позывного."""
    plane = Aeroplane(value, "Russia", 250, 10000)

    assert plane.callsign == "Unknown"


@pytest.mark.parametrize(
    "value",
    [None, -100, "abc", True, float("nan"), float("inf")],
)
def test_invalid_velocity(value):
    """Проверка некорректной скорости."""
    plane = Aeroplane("TEST", "Russia", value, 10000)

    assert plane.velocity is None


def test_negative_altitude():
    """Отрицательная высота допустима."""
    plane = Aeroplane("TEST", "Russia", 250, -50)

    assert plane.altitude == -50


def test_missing_altitude():
    """Проверка отсутствующей высоты."""
    plane = Aeroplane("TEST", "Russia", 250, None)

    assert plane.altitude is None
    assert plane.altitude_key() == float("-inf")


def test_missing_velocity():
    """Проверка отсутствующей скорости."""
    plane = Aeroplane("TEST", "Russia", None, 10000)

    assert plane.velocity_key() == float("-inf")


def test_compare_altitude():
    """Сравнение самолётов по высоте."""
    first = Aeroplane("TEST1", "Russia", 250, 10000)
    second = Aeroplane("TEST2", "Spain", 200, 12000)

    assert first < second
    assert second > first


def test_compare_velocity():
    """Сравнение самолётов по скорости."""
    first = Aeroplane("TEST1", "Russia", 250, 10000)
    second = Aeroplane("TEST2", "Spain", 200, 12000)

    assert first.compare_velocity(second) == 1
    assert second.compare_velocity(first) == -1
    assert first.compare_velocity(first) == 0


def test_compare_invalid_object(plane):
    """Сравнение с объектом другого класса."""
    with pytest.raises(TypeError):
        plane < 100

    with pytest.raises(TypeError):
        plane > 100


def test_to_dict(plane):
    """Преобразование объекта в словарь."""
    assert plane.to_dict() == {
        "callsign": "TEST123",
        "origin_country": "Russia",
        "velocity": 250,
        "altitude": 10000,
    }


def test_str(plane):
    """Проверка текстового представления."""
    result = str(plane)

    assert "TEST123" in result
    assert "Russia" in result
    assert "10000.00" in result
    assert "250.00" in result


def test_str_missing_data():
    """Вывод при отсутствии числовых данных."""
    plane = Aeroplane("TEST", "Russia", None, None)

    assert str(plane).count("Нет данных") == 2


def test_cast_to_object_list():
    """Преобразование ответа API в объекты."""
    raw_data = [
        [
            "abc123",
            "TEST123 ",
            "Russia",
            None,
            None,
            30.0,
            60.0,
            10000,
            False,
            250,
        ]
    ]

    result = Aeroplane.cast_to_object_list(raw_data)

    assert len(result) == 1
    assert isinstance(result[0], Aeroplane)
    assert result[0].callsign == "TEST123"
    assert result[0].altitude == 10000
    assert result[0].velocity == 250


def test_cast_invalid_data():
    """Пропуск некорректных записей API."""
    raw_data = [[], [1, 2], None, "invalid"]

    result = Aeroplane.cast_to_object_list(raw_data)

    assert result == []


def test_cast_empty_data():
    """Обработка пустого ответа API."""
    assert Aeroplane.cast_to_object_list([]) == []
