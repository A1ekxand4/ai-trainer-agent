"""Тесты для модуля логики (src/tasks.py)."""

import httpx
import pytest

from src.tasks import (
    add_training,
    delete_training,
    get_stats,
    get_trainings,
    get_weather,
    init_trainings,
    list_trainings,
)


@pytest.fixture(autouse=True)
def clear_state() -> None:
    """Очистка состояния перед каждым тестом."""
    init_trainings([])


def test_add_training() -> None:
    add_training("бег", 30)
    assert len(get_trainings()) == 1
    assert get_trainings()[0]["type"] == "бег"
    assert get_trainings()[0]["duration"] == 30


def test_list_empty() -> None:
    assert list_trainings() == "Список тренировок пуст. Добавьте первую тренировку!"


def test_list_not_empty() -> None:
    add_training("бег", 30)
    assert "0. бег - 30 мин." in list_trainings()


def test_get_stats() -> None:
    assert get_stats() == "Статистика пуста. Нет данных о тренировках."
    add_training("бег", 30)
    add_training("плавание", 45)
    stats = get_stats()
    assert "Всего тренировок: 2" in stats
    assert "Общее время: 75 минут" in stats


def test_delete_training() -> None:
    add_training("бег", 30)
    add_training("плавание", 45)
    assert delete_training(0) is True
    assert len(get_trainings()) == 1
    assert get_trainings()[0]["type"] == "плавание"
    assert delete_training(10) is False


def test_get_weather_success() -> None:
    """Тест успешного получения погоды (с подменой сети)."""

    def handler(request: httpx.Request) -> httpx.Response:
        # Проверяем, что запрос ушел куда надо и с какими параметрами
        assert request.method == "GET"
        assert str(request.url) == "https://wttr.in/Moscow?format=j1&lang=ru"

        # Возвращаем фейковый ответ
        return httpx.Response(
            200,
            json={
                "current_condition": [
                    {
                        "temp_C": "10",
                        "weatherDesc": [{"value": "Ясно"}],
                        "humidity": "50",
                        "windspeedKmph": "5",
                    }
                ]
            },
        )

    transport = httpx.MockTransport(handler)
    with httpx.Client(base_url="https://wttr.in", transport=transport) as client:
        init_trainings([], client)
        result = get_weather()
        assert "10°C" in result
        assert "Ясно" in result


def test_get_weather_timeout() -> None:
    """Тест таймаута при запросе."""

    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("Сервис не ответил", request=request)

    transport = httpx.MockTransport(handler)
    with httpx.Client(base_url="https://wttr.in", transport=transport) as client:
        init_trainings([], client)
        with pytest.raises(httpx.ReadTimeout):
            get_weather()


def test_get_weather_http_error() -> None:
    """Тест обработки ошибочного HTTP-статуса (например, 503)."""

    def handler(request: httpx.Request) -> httpx.Response:
        # Сервер вернул 503 Service Unavailable
        return httpx.Response(503, text="Service Unavailable")

    transport = httpx.MockTransport(handler)
    with httpx.Client(base_url="https://wttr.in", transport=transport) as client:
        init_trainings([], client)
        with pytest.raises(httpx.HTTPStatusError):
            get_weather()


def test_get_weather_invalid_json() -> None:
    """Тест обработки некорректного JSON (или отсутствия нужных полей)."""

    def handler(request: httpx.Request) -> httpx.Response:
        # Статус 200, но JSON битый
        return httpx.Response(200, json={"broken": "json"})

    transport = httpx.MockTransport(handler)
    with httpx.Client(base_url="https://wttr.in", transport=transport) as client:
        init_trainings([], client)
        # Ожидаем KeyError, так как не будет ключа "current_condition"
        with pytest.raises(KeyError):
            get_weather()
