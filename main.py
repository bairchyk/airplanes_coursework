import math

import requests

from src.aeroplane import Aeroplane
from src.api import AeroplanesAPI, BaseAPI
from src.storage import BaseStorage, JSONSaver
from src.utils import (
    filter_aeroplanes,
    get_aeroplanes_by_altitude,
    get_top_aeroplanes,
    print_aeroplanes,
)


def print_menu() -> None:
    """Вывод главного меню."""

    print("\n" + "=" * 40)
    print("AIRPLANES TRACKER")
    print("=" * 40)

    print("1. Загрузить самолёты по стране")
    print("2. Показать сохранённые самолёты")
    print("3. Топ N по высоте")
    print("4. Топ N по скорости")
    print("5. Фильтр по стране регистрации")
    print("6. Фильтр по диапазону высот")
    print("7. Удалить самолёт")
    print("8. Статистика")
    print("0. Выход")


def load_aeroplanes(
    api: BaseAPI,
    storage: BaseStorage,
) -> None:
    """Получение самолётов и сохранение в JSON."""

    country = input("Введите название страны: ")

    print("Получение данных...")

    raw_data = api.get_aeroplanes(country)

    aeroplanes = Aeroplane.cast_to_object_list(raw_data)

    storage.save_all(aeroplanes)

    print(f"Получено самолётов: {len(aeroplanes)}")
    print("Данные сохранены в JSON.")


def print_statistics(
    aeroplanes: list[Aeroplane],
) -> None:
    """Вывод общей статистики."""

    if not aeroplanes:
        print("Нет данных для статистики.")
        return

    altitudes = [plane.altitude for plane in aeroplanes if plane.altitude is not None]

    velocities = [plane.velocity for plane in aeroplanes if plane.velocity is not None]

    countries = {plane.origin_country for plane in aeroplanes if plane.origin_country != "Unknown"}

    print(f"Всего самолётов: {len(aeroplanes)}")
    print(f"Количество известных стран: {len(countries)}")

    if altitudes:
        print(f"Средняя высота: " f"{sum(altitudes) / len(altitudes):.2f} м")
        print(f"Максимальная высота: {max(altitudes):.2f} м")

    if velocities:
        print(f"Средняя скорость: " f"{sum(velocities) / len(velocities):.2f} м/с")
        print(f"Максимальная скорость: " f"{max(velocities):.2f} м/с")


def user_interaction(
    api: BaseAPI,
    storage: BaseStorage,
) -> None:
    """Взаимодействие с пользователем."""

    while True:
        print_menu()

        choice = input("Выберите действие: ").strip()

        try:
            if choice == "0":
                print("Программа завершена.")
                break

            elif choice == "1":
                load_aeroplanes(api, storage)

            elif choice == "2":
                aeroplanes = storage.get_aeroplanes()

                print_aeroplanes(aeroplanes[:20])

                print(f"Всего сохранено: {len(aeroplanes)}")

            elif choice in ("3", "4"):
                aeroplanes = storage.get_aeroplanes()

                try:
                    top_n = int(input("Введите количество самолётов: "))
                except ValueError:
                    print("Ошибка: необходимо ввести целое число.")
                    continue

                by = "altitude" if choice == "3" else "velocity"

                result = get_top_aeroplanes(
                    aeroplanes,
                    top_n,
                    by,
                )

                print_aeroplanes(result)

            elif choice == "5":
                aeroplanes = storage.get_aeroplanes()

                countries = input("Введите страны через запятую: ").split(",")

                result = filter_aeroplanes(
                    aeroplanes,
                    countries,
                )

                print_aeroplanes(result)

            elif choice == "6":
                aeroplanes = storage.get_aeroplanes()

                minimum = float(input("Минимальная высота, м: "))

                maximum = float(input("Максимальная высота, м: "))

                if not all(math.isfinite(value) for value in (minimum, maximum)):
                    raise ValueError("Высота должна быть конечным числом")

                result = get_aeroplanes_by_altitude(
                    aeroplanes,
                    minimum,
                    maximum,
                )

                print_aeroplanes(result)

            elif choice == "7":
                callsign = input("Введите позывной самолёта: ").strip().upper()

                aeroplanes = storage.get_aeroplanes()

                matches = [plane for plane in aeroplanes if plane.callsign.upper() == callsign]

                if not matches:
                    print("Самолёт не найден.")
                else:
                    for plane in matches:
                        storage.delete_aeroplane(plane)

                    print(f"Удалено записей: {len(matches)}")

            elif choice == "8":
                aeroplanes = storage.get_aeroplanes()

                print_statistics(aeroplanes)

            else:
                print("Неизвестная команда.")

        except requests.RequestException as error:
            print("Ошибка подключения к API:", error)

        except (ValueError, OSError, KeyError) as error:
            print("Ошибка:", error)


if __name__ == "__main__":
    try:
        api = AeroplanesAPI()
        storage = JSONSaver()

        user_interaction(api, storage)

    except (KeyboardInterrupt, EOFError):
        print("\nПрограмма завершена.")

    except OSError as error:
        print("Ошибка хранилища:", error)
