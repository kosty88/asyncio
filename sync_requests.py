import datetime

import requests


def get_people(person_id: int):
    """Синхронное получение персонажа из SWAPI"""
    try:
        response = requests.get(f"https://www.swapi.tech/api/people/{person_id}/")
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Ошибка: статус {response.status_code} для персонажа {person_id}")
            return None
    except Exception as e:
        print(f"Ошибка при запросе: {e}")
        return None


def main():
    """Пример синхронной загрузки нескольких персонажей"""
    print("Загрузка персонажей синхронно...")

    response_1 = get_people(1)
    response_2 = get_people(2)
    response_3 = get_people(3)
    response_4 = get_people(4)

    # Вывод имен персонажей
    for idx, response in enumerate([response_1, response_2, response_3, response_4], 1):
        if response and "result" in response:
            name = response["result"]["properties"]["name"]
            print(f"Персонаж {idx}: {name}")
        else:
            print(f"Персонаж {idx}: не загружен")


if __name__ == "__main__":
    start = datetime.datetime.now()
    main()
    elapsed = datetime.datetime.now() - start
    print(f"\nВремя выполнения: {elapsed}")
