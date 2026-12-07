"""Тесты для модуля работы с LLM (src/ai_chat.py)."""

from unittest.mock import MagicMock

import pytest

from src import ai_chat


@pytest.fixture(autouse=True)
def setup_chat() -> None:
    """Подготовка перед каждым тестом: подмена клиента и очистка истории."""
    # Подменяем реальный OpenAI клиент на мок-объект
    ai_chat._llm_client = MagicMock()
    ai_chat._model_name = "test-model"
    # Сбрасываем историю, оставляя только системный промпт
    ai_chat._chat_history = [{"role": "system", "content": "Test prompt"}]


def test_send_message_success() -> None:
    """Тест успешной отправки сообщения."""
    # Настраиваем мок, чтобы он вернул нужную структуру ответа
    mock_response = MagicMock()
    mock_response.choices[0].message.content = "Ответ от ИИ"
    ai_chat._llm_client.chat.completions.create.return_value = mock_response

    result = ai_chat.send_message_to_llm("Привет")

    assert result == "Ответ от ИИ"
    # Проверяем, что история обновилась (system + user + assistant)
    assert len(ai_chat._chat_history) == 3
    assert ai_chat._chat_history[1]["role"] == "user"
    assert ai_chat._chat_history[2]["role"] == "assistant"


def test_send_message_empty_response() -> None:
    """Тест, если модель вернула пустой ответ."""
    mock_response = MagicMock()
    mock_response.choices[0].message.content = None
    ai_chat._llm_client.chat.completions.create.return_value = mock_response

    with pytest.raises(RuntimeError, match="Ошибка при обращении"):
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
    # Имитируем, что в истории что-то было
    ai_chat._chat_history.append({"role": "user", "content": "test"})

    # Очищаем
    ai_chat.clear_chat_history()

    assert len(ai_chat._chat_history) == 1
    assert ai_chat._chat_history[0]["role"] == "system"
