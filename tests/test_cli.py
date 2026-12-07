"""Тесты для интерфейса командной строки (src/cli.py)."""

import pytest

from src import cli
from src.tasks import get_trainings, init_trainings


@pytest.fixture(autouse=True)
def clear_state() -> None:
    """Очистка состояния перед каждым тестом."""
    init_trainings([])


def test_cli_add_and_exit(monkeypatch) -> None:
    """Тест добавления тренировки и выхода."""
    inputs = iter(["add бег 30", "exit"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    cli.cli()

    assert len(get_trainings()) == 1
    assert get_trainings()[0]["type"] == "бег"


def test_cli_invalid_inputs(monkeypatch) -> None:
    """Тест обработки ошибочного ввода."""
    inputs = iter(["unknown", "add", "add бег много", "add бег -5", "exit"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    cli.cli()

    assert len(get_trainings()) == 0


def test_cli_list_and_stats(monkeypatch) -> None:
    """Тест команд list и stats."""
    init_trainings([{"type": "бег", "duration": 30}])
    inputs = iter(["list", "stats", "exit"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    cli.cli()


def test_cli_delete_and_errors(monkeypatch) -> None:
    """Тест команды delete и обработки ошибок."""
    init_trainings([{"type": "бег", "duration": 30}])

    inputs = iter(["delete", "delete текст", "delete 5", "delete 0", "exit"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    cli.cli()

    # После удаления 0 (бега) список должен стать пустым
    assert len(get_trainings()) == 0


def test_cli_error_branches(monkeypatch) -> None:
    """Тест обработки ошибок в интерфейсе."""

    from src import cli
    from src.tasks import init_trainings

    init_trainings([])

    # Имитируем ввод: неизвестная команда, неверный индекс, ошибка сети, выход
    inputs = iter(
        [
            "unknown",
            "delete",
            "delete abc",
            "delete 10",
            "weather",  # эта команда вызовет ошибку, так как клиент не настроен
            "exit",
        ]
    )
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    # Запускаем cli. Он должен отработать все ошибки и не упасть
    cli.cli()

    # Если тест дошел сюда, значит, все ошибки были перехвачены
    assert True


def test_cli_chat_mode(monkeypatch) -> None:
    """Тест входа в режим чата и выхода из него."""
    from unittest.mock import patch

    from src import cli

    # Имитируем ввод: зайти в чат, очистить историю, выйти из чата, выйти из программы
    inputs = iter(["chat", "/clear", "/exit", "exit"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    # Подменяем функцию отправки в LLM, чтобы не делать реальных запросов
    with patch("src.cli.send_message_to_llm", return_value="Ответ от ИИ"):
        cli.cli()
