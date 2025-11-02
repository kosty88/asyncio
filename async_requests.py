import asyncio
import datetime

import aiohttp
from more_itertools import chunked

from models import DbSession, SwapiPeople, close_orm, init_orm

MAX_REQUESTS = 10


async def get_people(person_id: int, http_session: aiohttp.ClientSession):
    """Получение персонажа по ID из SWAPI API"""
    try:
        response = await http_session.get(
            f"https://www.swapi.tech/api/people/{person_id}/"
        )
        if response.status == 200:
            json_data = await response.json()
            return json_data.get("result")
        else:
            print(f"Персонаж с ID {person_id} не найден (статус {response.status})")
            return None
    except Exception as e:
        print(f"Ошибка при получении персонажа {person_id}: {e}")
        return None


async def insert_results(results: list[dict]):
    """Вставка персонажей в базу данных"""
    async with DbSession() as session:
        orm_people = []
        for person_data in results:
            if person_data and "properties" in person_data:
                props = person_data["properties"]
                swapi_person = SwapiPeople(
                    id=int(person_data["uid"]),
                    birth_year=props.get("birth_year"),
                    eye_color=props.get("eye_color"),
                    gender=props.get("gender"),
                    hair_color=props.get("hair_color"),
                    homeworld=props.get("homeworld"),
                    mass=props.get("mass"),
                    name=props.get("name"),
                    skin_color=props.get("skin_color"),
                    height=props.get("height"),
                )
                orm_people.append(swapi_person)

        if orm_people:
            session.add_all(orm_people)
            await session.commit()
            print(f"Сохранено {len(orm_people)} персонажей в базу данных")


async def main():
    print("Инициализация базы данных...")
    await init_orm()

    print("Начало загрузки персонажей из SWAPI...")
    async with aiohttp.ClientSession() as http_session:
        # SWAPI имеет около 82 персонажей, пробуем до 100
        for chunk_i in chunked(range(1, 101), MAX_REQUESTS):
            coros = [get_people(i, http_session) for i in chunk_i]
            results = await asyncio.gather(*coros)

            # Фильтруем None результаты
            valid_results = [r for r in results if r is not None]

            if valid_results:
                coro = insert_results(valid_results)
                task = asyncio.create_task(coro)

    # Ожидаем завершения всех задач
    tasks = asyncio.all_tasks()
    main_task = asyncio.current_task()
    tasks.remove(main_task)
    for task in tasks:
        await task

    print("Закрытие соединения с базой данных...")
    await close_orm()
    print("Готово!")


if __name__ == "__main__":
    start = datetime.datetime.now()
    asyncio.run(main())
    elapsed = datetime.datetime.now() - start
    print(f"\nВремя выполнения: {elapsed}")
