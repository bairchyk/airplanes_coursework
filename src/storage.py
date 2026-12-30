import json
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

from src.aeroplane import Aeroplane


class BaseStorage(ABC):
    """Абстрактный класс хранилища самолётов."""

    @abstractmethod
    def add_aeroplane(self, aeroplane: Aeroplane) -> None:
        """Добавление самолёта."""
        pass

    @abstractmethod
    def get_aeroplanes(
        self,
        **criteria: Any,
    ) -> list[Aeroplane]:
        """Получение самолётов по критериям."""
        pass

    @abstractmethod
    def delete_aeroplane(self, aeroplane: Aeroplane) -> None:
        """Удаление самолёта."""
        pass

    @abstractmethod
    def save_all(self, aeroplanes: list[Aeroplane]) -> None:
        """Сохранение списка самолётов."""
        pass


class JSONSaver(BaseStorage):
    """Хранилище самолётов в JSON-файле."""

    def __init__(
        self,
        filename: str | Path = "data/airplanes.json",
    ) -> None:
        self.__filename = Path(filename)

        self.__filename.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        if not self.__filename.exists():
            self.__write_data([])

    def __read_data(self) -> list[dict[str, Any]]:
        """Чтение данных из JSON-файла."""

        with self.__filename.open(
            "r",
            encoding="utf-8",
        ) as file:
            data = json.load(file)

        if not isinstance(data, list):
            raise ValueError("Некорректная структура JSON")

        if not all(isinstance(item, dict) for item in data):
            raise ValueError("Некорректные записи в JSON")

        return data

    def __write_data(
        self,
        data: list[dict[str, Any]],
    ) -> None:
        """Запись данных в JSON-файл."""

        with self.__filename.open(
            "w",
            encoding="utf-8",
        ) as file:
            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=4,
                allow_nan=False,
            )

    def add_aeroplane(self, aeroplane: Aeroplane) -> None:
        """Добавление одного самолёта без дубликатов."""

        data = self.__read_data()
        new_plane = aeroplane.to_dict()

        if new_plane not in data:
            data.append(new_plane)
            self.__write_data(data)

    def save_all(self, aeroplanes: list[Aeroplane]) -> None:
        """Сохранение нового набора самолётов."""

        data = [plane.to_dict() for plane in aeroplanes]

        self.__write_data(data)

    def get_aeroplanes(
        self,
        **criteria: Any,
    ) -> list[Aeroplane]:
        """Получение самолётов по критериям."""

        data = self.__read_data()
        result = []

        for item in data:
            matches = all(key in item and item[key] == value for key, value in criteria.items())

            if matches:
                result.append(
                    Aeroplane(
                        callsign=item["callsign"],
                        origin_country=item["origin_country"],
                        velocity=item["velocity"],
                        altitude=item["altitude"],
                    )
                )

        return result

    def delete_aeroplane(self, aeroplane: Aeroplane) -> None:
        """Удаление самолёта из JSON-файла."""

        data = self.__read_data()
        target = aeroplane.to_dict()

        data = [item for item in data if item != target]

        self.__write_data(data)
