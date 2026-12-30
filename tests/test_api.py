from unittest.mock import Mock, patch

import pytest
import requests

from src.api import AeroplanesAPI, BaseAPI


@pytest.fixture
def api():
    """Создание экземпляра API."""
    return AeroplanesAPI()


@pytest.fixture
def coordinates():
    """Тестовые координаты страны."""
    return {
        "lamin": 27.0,
        "lamax": 44.0,
        "lomin": -18.0,
        "lomax": 5.0,
    }


@pytest.fixture
def raw_plane():
    """Тестовая запись самолёта."""
    return [
        "abc123",
        "TEST123",
        "Spain",
        None,
        None,
        3.0,
        40.0,
        10000,
        False,
        250,
    ]


def make_response(data):
    """Создание имитации HTTP-ответа."""
    response = Mock()
    response.json.return_value = data
    response.raise_for_status.return_value = None
    return response


def test_base_api_is_abstract():
    """Проверка абстрактного класса."""
    with pytest.raises(TypeError):
        BaseAPI()


def test_api_inheritance(api):
    """Проверка наследования."""
    assert isinstance(api, BaseAPI)


@patch("src.api.requests.get")
def test_get_coordinates(mock_get, api, coordinates):
    """Успешное получение координат."""

    mock_get.return_value = make_response([{"boundingbox": ["27", "44", "-18", "5"]}])

    result = api.get_coordinates("Spain")

    assert result == coordinates

    mock_get.assert_called_once_with(
        api.NOMINATIM_URL,
        params={
            "country": "Spain",
            "format": "json",
            "limit": 1,
            "featuretype": "country",
        },
        headers={"User-Agent": "AirplanesCoursework/1.0"},
        timeout=15,
    )

    mock_get.return_value.raise_for_status.assert_called_once()


@pytest.mark.parametrize("country", ["", "   ", None, 123])
@patch("src.api.requests.get")
def test_invalid_country(mock_get, api, country):
    """Проверка некорректного названия страны."""

    with pytest.raises(ValueError):
        api.get_coordinates(country)

    mock_get.assert_not_called()


@patch("src.api.requests.get")
def test_country_not_found(mock_get, api):
    """Несуществующая страна."""

    mock_get.return_value = make_response([])

    with pytest.raises(ValueError, match="не найдена"):
        api.get_coordinates("UnknownCountry")


@patch("src.api.requests.get")
def test_invalid_nominatim_response(mock_get, api):
    """Некорректный формат ответа Nominatim."""

    mock_get.return_value = make_response({})

    with pytest.raises(ValueError, match="формат"):
        api.get_coordinates("Spain")


@pytest.mark.parametrize(
    "data",
    [
        [{}],
        [None],
        [{"boundingbox": None}],
        [{"boundingbox": ["27", "44"]}],
        [{"boundingbox": ["abc", "44", "-18", "5"]}],
    ],
)
@patch("src.api.requests.get")
def test_invalid_boundingbox(mock_get, api, data):
    """Проверка повреждённых координат."""

    mock_get.return_value = make_response(data)

    with pytest.raises(ValueError, match="координаты"):
        api.get_coordinates("Spain")


@pytest.mark.parametrize(
    "boundingbox",
    [
        ["-100", "44", "-18", "5"],
        ["44", "27", "-18", "5"],
        ["27", "44", "-200", "5"],
        ["27", "44", "5", "-18"],
        ["nan", "44", "-18", "5"],
        ["27", "inf", "-18", "5"],
    ],
)
@patch("src.api.requests.get")
def test_invalid_coordinate_range(mock_get, api, boundingbox):
    """Проверка диапазона координат."""

    mock_get.return_value = make_response([{"boundingbox": boundingbox}])

    with pytest.raises(ValueError):
        api.get_coordinates("Spain")


@patch("src.api.requests.get")
def test_get_aeroplanes(mock_get, api, coordinates, raw_plane):
    """Успешное получение самолётов."""

    mock_get.side_effect = [
        make_response([{"boundingbox": ["27", "44", "-18", "5"]}]),
        make_response({"states": [raw_plane]}),
    ]

    result = api.get_aeroplanes("Spain")

    assert result == [raw_plane]
    assert mock_get.call_count == 2

    mock_get.assert_called_with(
        api.OPENSKY_URL,
        params=coordinates,
        headers=None,
        timeout=30,
    )


@pytest.mark.parametrize("states", [None, []])
@patch("src.api.requests.get")
def test_empty_aeroplanes(mock_get, api, states):
    """Отсутствие самолётов."""

    mock_get.side_effect = [
        make_response([{"boundingbox": ["27", "44", "-18", "5"]}]),
        make_response({"states": states}),
    ]

    assert api.get_aeroplanes("Spain") == []


@pytest.mark.parametrize(
    "data",
    [
        [],
        None,
        {},
        {"states": "invalid"},
        {"states": 123},
    ],
)
@patch("src.api.requests.get")
def test_invalid_opensky_response(mock_get, api, data):
    """Некорректный ответ OpenSky."""

    mock_get.side_effect = [
        make_response([{"boundingbox": ["27", "44", "-18", "5"]}]),
        make_response(data),
    ]

    with pytest.raises(ValueError):
        api.get_aeroplanes("Spain")


@patch("src.api.requests.get")
def test_skip_invalid_planes(mock_get, api, raw_plane):
    """Пропуск повреждённых записей самолётов."""

    mock_get.side_effect = [
        make_response([{"boundingbox": ["27", "44", "-18", "5"]}]),
        make_response(
            {
                "states": [
                    raw_plane,
                    None,
                    [],
                    [1, 2],
                    "invalid",
                ]
            }
        ),
    ]

    assert api.get_aeroplanes("Spain") == [raw_plane]


@patch("src.api.requests.get")
def test_connection_error(mock_get, api):
    """Отсутствие подключения к интернету."""

    mock_get.side_effect = requests.ConnectionError("Connection failed")

    with pytest.raises(requests.ConnectionError):
        api.get_coordinates("Spain")


@patch("src.api.requests.get")
def test_timeout(mock_get, api):
    """Превышение времени ожидания."""

    mock_get.side_effect = requests.Timeout("Request timeout")

    with pytest.raises(requests.Timeout):
        api.get_coordinates("Spain")


@patch("src.api.requests.get")
def test_http_error(mock_get, api):
    """Ошибка HTTP."""

    response = Mock()
    response.raise_for_status.side_effect = requests.HTTPError("HTTP 500")

    mock_get.return_value = response

    with pytest.raises(requests.HTTPError):
        api.get_coordinates("Spain")


@patch("src.api.requests.get")
def test_invalid_json(mock_get, api):
    """Сервер вернул некорректный JSON."""

    response = Mock()
    response.json.side_effect = ValueError("Invalid JSON")

    mock_get.return_value = response

    with pytest.raises(ValueError, match="JSON"):
        api.get_coordinates("Spain")
