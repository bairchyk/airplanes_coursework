import math
from typing import Any


class Aeroplane:
    """Класс для представления информации о самолёте."""

    def __init__(
        self,
        callsign: str | None,
        origin_country: str,
        velocity: float | None,
        altitude: float | None,
    ) -> None:
        self.__callsign = self.__validate_text(callsign)
        self.__origin_country = self.__validate_text(origin_country)
        self.__velocity = self.__validate_number(velocity)
        self.__altitude = self.__validate_number(altitude, allow_negative=True)

    @staticmethod
    def __validate_text(value: str | None) -> str:
        """Валидация текстовых данных."""
        if not isinstance(value, str) or not value.strip():
            return "Unknown"

        return value.strip()

    @staticmethod
    def __validate_number(
        value: float | None,
        allow_negative: bool = False,
    ) -> float | None:
        """Валидация числовых данных."""
        if isinstance(value, bool):
            return None

        if not isinstance(value, (int, float)):
            return None

        if not math.isfinite(value):
            return None

        if value < 0 and not allow_negative:
            return None

        return float(value)

    @property
    def callsign(self) -> str:
        return self.__callsign

    @property
    def origin_country(self) -> str:
        return self.__origin_country

    @property
    def velocity(self) -> float | None:
        return self.__velocity

    @property
    def altitude(self) -> float | None:
        return self.__altitude

    def __lt__(self, other: object) -> bool:
        """Сравнение самолётов по высоте."""
        if not isinstance(other, Aeroplane):
            return NotImplemented

        return self.altitude_key() < other.altitude_key()

    def __gt__(self, other: object) -> bool:
        """Сравнение самолётов по высоте."""
        if not isinstance(other, Aeroplane):
            return NotImplemented

        return self.altitude_key() > other.altitude_key()

    def altitude_key(self) -> float:
        """Ключ сортировки по высоте."""
        if self.altitude is None:
            return float("-inf")

        return self.altitude

    def velocity_key(self) -> float:
        """Ключ сортировки по скорости."""
        if self.velocity is None:
            return float("-inf")

        return self.velocity

    def compare_velocity(self, other: "Aeroplane") -> int:
        """Сравнение самолётов по скорости."""
        first = self.velocity_key()
        second = other.velocity_key()

        return (first > second) - (first < second)

    def __str__(self) -> str:
        """Человекочитаемое представление самолёта."""
        altitude = f"{self.altitude:.2f} м" if self.altitude is not None else "Нет данных"

        velocity = f"{self.velocity:.2f} м/с" if self.velocity is not None else "Нет данных"

        return (
            f"Позывной: {self.callsign}\n"
            f"Страна регистрации: {self.origin_country}\n"
            f"Высота: {altitude}\n"
            f"Скорость: {velocity}"
        )

    @classmethod
    def cast_to_object_list(cls, data: list[list[Any]]) -> list["Aeroplane"]:
        """Преобразование ответа API в список объектов."""
        aeroplanes = []

        for plane in data:
            if not isinstance(plane, list) or len(plane) < 10:
                continue

            aeroplane = cls(
                callsign=plane[1],
                origin_country=plane[2],
                velocity=plane[9],
                altitude=plane[7],
            )

            aeroplanes.append(aeroplane)

        return aeroplanes

    def to_dict(self) -> dict[str, Any]:
        """Преобразование объекта в словарь."""
        return {
            "callsign": self.callsign,
            "origin_country": self.origin_country,
            "velocity": self.velocity,
            "altitude": self.altitude,
        }
