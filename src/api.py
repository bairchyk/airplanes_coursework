import math
from abc import ABC, abstractmethod
from typing import Any

import requests


class BaseAPI(ABC):
    """Абстрактный класс для работы с внешними API."""

    @abstractmethod
    def get_coordinates(self, country: str) -> dict[str, float]:
        """Получение географических границ страны."""
        pass

    @abstractmethod
    def get_aeroplanes(self, country: str) -> list[list[Any]]:
        """Получение информации о самолётах."""
        pass


class AeroplanesAPI(BaseAPI):
    """Класс для работы с Nominatim и OpenSky API."""

    NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
    OPENSKY_URL = "https://opensky-network.org/api/states/all"

    @staticmethod
    def __get_json(
        url: str,
        params: dict[str, Any],
        timeout: int,
        headers: dict[str, str] | None = None,
    ) -> Any:
        """Выполнение HTTP-запроса и получение JSON."""

        response = requests.get(
            url,
            params=params,
            headers=headers,
            timeout=timeout,
        )

        response.raise_for_status()

        try:
            return response.json()

        except ValueError as error:
            raise ValueError("Сервер вернул некорректный JSON") from error

    def get_coordinates(self, country: str) -> dict[str, float]:
        """Получение географических границ страны."""

        if not isinstance(country, str) or not country.strip():
            raise ValueError("Название страны не может быть пустым")

        params = {
            "country": country.strip(),
            "format": "json",
            "limit": 1,
            "featuretype": "country",
        }

        headers = {"User-Agent": "AirplanesCoursework/1.0"}

        data = self.__get_json(
            self.NOMINATIM_URL,
            params=params,
            timeout=15,
            headers=headers,
        )

        if not isinstance(data, list):
            raise ValueError("Некорректный формат ответа Nominatim")

        if not data:
            raise ValueError(f"Страна '{country}' не найдена")

        try:
            boundingbox = data[0]["boundingbox"]

            if not isinstance(boundingbox, list):
                raise ValueError

            if len(boundingbox) != 4:
                raise ValueError

            lamin, lamax, lomin, lomax = map(float, boundingbox)

        except (KeyError, IndexError, TypeError, ValueError) as error:
            raise ValueError("Не удалось получить координаты страны") from error

        if not all(math.isfinite(value) for value in (lamin, lamax, lomin, lomax)):
            raise ValueError("Координаты должны быть конечными числами")

        if not (-90 <= lamin <= lamax <= 90 and -180 <= lomin <= lomax <= 180):
            raise ValueError("Получены некорректные границы страны")

        return {
            "lamin": lamin,
            "lamax": lamax,
            "lomin": lomin,
            "lomax": lomax,
        }

    def get_aeroplanes(self, country: str) -> list[list[Any]]:
        """Получение информации о самолётах."""

        coordinates = self.get_coordinates(country)

        data = self.__get_json(
            self.OPENSKY_URL,
            params=coordinates,
            timeout=30,
        )

        if not isinstance(data, dict):
            raise ValueError("Некорректный формат ответа OpenSky")

        if "states" not in data:
            raise ValueError("В ответе OpenSky отсутствует поле states")

        states = data["states"]

        if states is None:
            return []

        if not isinstance(states, list):
            raise ValueError("Некорректный список самолётов")

        return [plane for plane in states if isinstance(plane, list) and len(plane) >= 10]
