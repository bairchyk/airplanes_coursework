from src.aeroplane import Aeroplane


def filter_aeroplanes(
    aeroplanes: list[Aeroplane],
    countries: list[str],
) -> list[Aeroplane]:
    """Фильтрация самолётов по странам регистрации."""

    normalized = {country.strip().casefold() for country in countries if country.strip()}

    if not normalized:
        return aeroplanes.copy()

    return [plane for plane in aeroplanes if plane.origin_country.casefold() in normalized]


def get_aeroplanes_by_altitude(
    aeroplanes: list[Aeroplane],
    min_altitude: float,
    max_altitude: float,
) -> list[Aeroplane]:
    """Фильтрация по диапазону высот."""

    if min_altitude > max_altitude:
        raise ValueError("Минимальная высота больше максимальной")

    return [
        plane for plane in aeroplanes if plane.altitude is not None and min_altitude <= plane.altitude <= max_altitude
    ]


def sort_aeroplanes(
    aeroplanes: list[Aeroplane],
    by: str = "altitude",
) -> list[Aeroplane]:
    """Сортировка самолётов по убыванию."""

    if by == "altitude":
        return sorted(
            aeroplanes,
            key=Aeroplane.altitude_key,
            reverse=True,
        )

    if by == "velocity":
        return sorted(
            aeroplanes,
            key=Aeroplane.velocity_key,
            reverse=True,
        )

    raise ValueError("Неизвестный параметр сортировки")


def get_top_aeroplanes(
    aeroplanes: list[Aeroplane],
    top_n: int,
    by: str = "altitude",
) -> list[Aeroplane]:
    """Получение топ N самолётов."""

    if top_n <= 0:
        raise ValueError("Количество должно быть больше нуля")

    sorted_planes = sort_aeroplanes(aeroplanes, by)

    return sorted_planes[:top_n]


def print_aeroplanes(
    aeroplanes: list[Aeroplane],
) -> None:
    """Вывод информации о самолётах."""

    if not aeroplanes:
        print("Самолёты не найдены.")
        return

    print(f"\nКоличество самолётов: {len(aeroplanes)}")

    for number, plane in enumerate(aeroplanes, start=1):
        print("-" * 40)
        print(f"Самолёт №{number}")
        print(plane)
