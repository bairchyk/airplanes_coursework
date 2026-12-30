import json

import pytest

from src.aeroplane import Aeroplane
from src.storage import BaseStorage, JSONSaver


@pytest.fixture
def storage(tmp_path):
    """Создание временного JSON-хранилища."""
    return JSONSaver(tmp_path / "airplanes.json")


@pytest.fixture
def plane():
    """Создание тестового самолёта."""
    return Aeroplane("TEST123", "Russia", 250, 10000)


@pytest.fixture
def planes():
    """Создание списка тестовых самолётов."""
    return [
        Aeroplane("TEST1", "Russia", 250, 10000),
        Aeroplane("TEST2", "France", 200, 12000),
        Aeroplane("TEST3", "Russia", 300, 8000),
    ]


def test_base_storage_is_abstract():
    """Проверка абстрактного класса."""
    with pytest.raises(TypeError):
        BaseStorage()


def test_storage_inheritance(storage):
    """Проверка наследования."""
    assert isinstance(storage, BaseStorage)


def test_create_file(tmp_path):
    """Проверка автоматического создания файла."""
    path = tmp_path / "airplanes.json"

    JSONSaver(path)

    assert path.exists()
    assert json.loads(path.read_text(encoding="utf-8")) == []


def test_create_directory(tmp_path):
    """Проверка создания отсутствующей директории."""
    path = tmp_path / "new_folder" / "airplanes.json"

    JSONSaver(path)

    assert path.parent.exists()
    assert path.exists()


def test_empty_storage(storage):
    """Проверка пустого хранилища."""
    assert storage.get_aeroplanes() == []


def test_add_aeroplane(storage, plane):
    """Добавление одного самолёта."""
    storage.add_aeroplane(plane)

    result = storage.get_aeroplanes()

    assert len(result) == 1
    assert isinstance(result[0], Aeroplane)
    assert result[0].to_dict() == plane.to_dict()


def test_add_multiple_aeroplanes(storage, planes):
    """Добавление нескольких самолётов."""
    for plane in planes:
        storage.add_aeroplane(plane)

    assert len(storage.get_aeroplanes()) == 3


def test_no_duplicates(storage, plane):
    """Проверка отсутствия дубликатов."""
    storage.add_aeroplane(plane)
    storage.add_aeroplane(plane)

    assert len(storage.get_aeroplanes()) == 1


def test_save_all(storage, planes):
    """Сохранение списка самолётов."""
    storage.save_all(planes)

    result = storage.get_aeroplanes()

    assert len(result) == 3

    assert [p.to_dict() for p in result] == [p.to_dict() for p in planes]


def test_save_all_replaces_data(storage, planes, plane):
    """Замена ранее сохранённых данных."""
    storage.save_all(planes)
    storage.save_all([plane])

    result = storage.get_aeroplanes()

    assert len(result) == 1
    assert result[0].callsign == "TEST123"


def test_save_empty_list(storage, planes):
    """Очистка хранилища."""
    storage.save_all(planes)
    storage.save_all([])

    assert storage.get_aeroplanes() == []


def test_filter_by_country(storage, planes):
    """Фильтрация по стране регистрации."""
    storage.save_all(planes)

    result = storage.get_aeroplanes(origin_country="Russia")

    assert len(result) == 2

    assert all(p.origin_country == "Russia" for p in result)


def test_filter_by_callsign(storage, planes):
    """Фильтрация по позывному."""
    storage.save_all(planes)

    result = storage.get_aeroplanes(callsign="TEST2")

    assert len(result) == 1
    assert result[0].origin_country == "France"


def test_filter_by_altitude(storage, planes):
    """Фильтрация по высоте."""
    storage.save_all(planes)

    result = storage.get_aeroplanes(altitude=12000)

    assert len(result) == 1
    assert result[0].callsign == "TEST2"


def test_filter_multiple_criteria(storage, planes):
    """Фильтрация по нескольким критериям."""
    storage.save_all(planes)

    result = storage.get_aeroplanes(
        origin_country="Russia",
        velocity=300,
    )

    assert len(result) == 1
    assert result[0].callsign == "TEST3"


def test_filter_no_matches(storage, planes):
    """Отсутствие подходящих самолётов."""
    storage.save_all(planes)

    result = storage.get_aeroplanes(origin_country="Japan")

    assert result == []


def test_filter_unknown_criterion(storage, planes):
    """Несуществующий критерий фильтрации."""
    storage.save_all(planes)

    assert storage.get_aeroplanes(unknown="value") == []


def test_delete_aeroplane(storage, planes):
    """Удаление одного самолёта."""
    storage.save_all(planes)
    storage.delete_aeroplane(planes[0])

    result = storage.get_aeroplanes()

    assert len(result) == 2
    assert all(p.callsign != "TEST1" for p in result)


def test_delete_missing_aeroplane(storage, planes, plane):
    """Удаление отсутствующего самолёта."""
    storage.save_all(planes)
    storage.delete_aeroplane(plane)

    assert len(storage.get_aeroplanes()) == 3


def test_delete_from_empty_storage(storage, plane):
    """Удаление из пустого хранилища."""
    storage.delete_aeroplane(plane)

    assert storage.get_aeroplanes() == []


def test_data_persistence(tmp_path, plane):
    """Сохранение данных между запусками."""
    path = tmp_path / "airplanes.json"

    first_storage = JSONSaver(path)
    first_storage.add_aeroplane(plane)

    second_storage = JSONSaver(path)

    result = second_storage.get_aeroplanes()

    assert len(result) == 1
    assert result[0].to_dict() == plane.to_dict()


def test_json_structure(tmp_path, plane):
    """Проверка структуры записанного JSON."""
    path = tmp_path / "airplanes.json"

    storage = JSONSaver(path)
    storage.add_aeroplane(plane)

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    assert isinstance(data, list)
    assert data == [plane.to_dict()]


def test_missing_values(storage):
    """Сохранение отсутствующих числовых данных."""
    plane = Aeroplane("TEST", "Russia", None, None)

    storage.add_aeroplane(plane)

    result = storage.get_aeroplanes()

    assert result[0].velocity is None
    assert result[0].altitude is None


def test_unicode_data(storage):
    """Проверка сохранения кириллицы."""
    plane = Aeroplane("TEST", "Россия", 250, 10000)

    storage.add_aeroplane(plane)

    result = storage.get_aeroplanes()

    assert result[0].origin_country == "Россия"


def test_invalid_json(tmp_path):
    """Обработка повреждённого JSON."""
    path = tmp_path / "airplanes.json"

    path.write_text("invalid json", encoding="utf-8")

    storage = JSONSaver(path)

    with pytest.raises(json.JSONDecodeError):
        storage.get_aeroplanes()


@pytest.mark.parametrize("data", [{}, 123, "invalid", None])
def test_invalid_json_structure(tmp_path, data):
    """Обработка некорректной структуры JSON."""
    path = tmp_path / "airplanes.json"

    path.write_text(
        json.dumps(data),
        encoding="utf-8",
    )

    storage = JSONSaver(path)

    with pytest.raises(ValueError):
        storage.get_aeroplanes()


def test_invalid_json_records(tmp_path):
    """Обработка некорректных записей."""
    path = tmp_path / "airplanes.json"

    path.write_text(
        json.dumps([1, 2, 3]),
        encoding="utf-8",
    )

    storage = JSONSaver(path)

    with pytest.raises(ValueError):
        storage.get_aeroplanes()


def test_missing_json_fields(tmp_path):
    """Обработка записи с отсутствующими полями."""
    path = tmp_path / "airplanes.json"

    path.write_text(
        json.dumps([{"callsign": "TEST"}]),
        encoding="utf-8",
    )

    storage = JSONSaver(path)

    with pytest.raises(KeyError):
        storage.get_aeroplanes()
