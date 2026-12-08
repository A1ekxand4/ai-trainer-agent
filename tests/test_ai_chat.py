"""Тесты для модуля ai_chat."""

from unittest.mock import MagicMock

import pytest

from src import ai_chat


@pytest.fixture(autouse=True)
def setup_chat() -> None:
    """Подготовка перед каждым тестом."""
    ai_chat._llm_client = MagicMock()
    ai_chat._model_name = "test-model"
    ai_chat._chat_history = [{"role": "system", "content": "Test system prompt"}]


def test_send_message_success() -> None:
    """Тест успешной отправки сообщения и проверка аргументов."""
    mock_response = MagicMock()
    mock_response.choices[0].message.content = "Ответ от ИИ"
    ai_chat._llm_client.chat.completions.create.return_value = mock_response

    result = ai_chat.send_message_to_llm("Привет")

    assert result == "Ответ от ИИ"
    # Проверяем, что в историю добавились user и assistant
    assert len(ai_chat._chat_history) == 3
    assert ai_chat._chat_history[1]["role"] == "user"
    assert ai_chat._chat_history[2]["role"] == "assistant"

    # Проверяем аргументы, с которыми был вызван API
    ai_chat._llm_client.chat.completions.create.assert_called_once()
    args, kwargs = ai_chat._llm_client.chat.completions.create.call_args
    assert kwargs["model"] == "test-model"
    assert len(kwargs["messages"]) == 2  # system + user
    assert kwargs["messages"][1]["content"] == "Привет"


def test_send_message_empty_response() -> None:
    """Тест, если модель вернула пустой ответ (или из пробелов)."""
    mock_response = MagicMock()
    mock_response.choices[0].message.content = "   "  # Только пробелы
    ai_chat._llm_client.chat.completions.create.return_value = mock_response

    with pytest.raises(RuntimeError, match="Модель вернула пустой ответ"):
        ai_chat.send_message_to_llm("Привет")


def test_send_message_api_error() -> None:
    """Тест ошибки API (история не должна обновляться)."""
    ai_chat._llm_client.chat.completions.create.side_effect = Exception("API Error")

    with pytest.raises(RuntimeError):
        ai_chat.send_message_to_llm("Привет")

    # История должна остаться неизменной (только system)
    assert len(ai_chat._chat_history) == 1


def test_clear_history() -> None:
    """Тест очистки истории."""
    ai_chat._chat_history.append({"role": "user", "content": "test"})
    ai_chat.clear_chat_history()
    assert len(ai_chat._chat_history) == 1
    assert ai_chat._chat_history[0]["role"] == "system"
