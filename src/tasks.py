"""Модуль для работы с данными тренировок и сетью."""

from httpx import Client

# Глобальное состояние
_trainings: list[dict] = []
_client: Client | None = None


def init_trainings(trainings: list[dict], client: Client | None = None) -> None:
    """Инициализация списка тренировок и HTTP-клиента."""
    global _trainings, _client
    _trainings = trainings
    _client = client


def get_trainings() -> list[dict]:
    """Получение списка тренировок."""
    return _trainings


def add_training(training_type: str, duration: int) -> None:
    """Добавляет тренировку в список."""
    _trainings.append({"type": training_type, "duration": duration})


def list_trainings() -> str:
    """Возвращает форматированный список тренировок."""
    if not _trainings:
        return "Список тренировок пуст. Добавьте первую тренировку!"

    output = "--- Ваши тренировки ---\n"
    for index, training in enumerate(_trainings):
        output += f"{index}. {training['type']} - {training['duration']} мин.\n"
    return output


def get_stats() -> str:
    """Возвращает общую статистику."""
    if not _trainings:
        return "Статистика пуста. Нет данных о тренировках."

    total_time = sum(t["duration"] for t in _trainings)
    return f"\nВсего тренировок: {len(_trainings)}\nОбщее время: {total_time} минут\n"


def delete_training(index: int) -> bool:
    """Удаляет тренировку по индексу. Возвращает True при успехе."""
    if 0 <= index < len(_trainings):
        _trainings.pop(index)
        return True
    return False


def get_weather() -> str:
    """Получает текущую погоду в Москве через wttr.in."""
    if _client is None:
        raise RuntimeError("HTTP client is not initialized")

    # Отправляем GET запрос с параметрами
    response = _client.get("/Moscow", params={"format": "j1", "lang": "ru"})

    # Проверяем HTTP-статус (если 4xx или 5xx, будет исключение)
    response.raise_for_status()

    # Разбираем JSON
    data = response.json()
    current = data["current_condition"][0]

    return (
        f"Текущая погода в Москве: {current['temp_C']}°C\n"
        f"Описание: {current['weatherDesc'][0]['value']}\n"
        f"Влажность: {current['humidity']}%\n"
        f"Скорость ветра: {current['windspeedKmph']} км/ч"
    )
