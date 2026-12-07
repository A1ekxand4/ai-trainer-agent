"""Модуль для работы с языковой моделью и историей чата."""

import os
import httpx
from openai import OpenAI

# Глобальное состояние
_chat_history: list[dict] = []
_llm_client: OpenAI | None = None
_model_name: str = ""

SYSTEM_PROMPT = (
    "Ты — персональный фитнес-ассистент. Твоя задача — помогать пользователю "
    "составлять планы тренировок, объяснять технику упражнений и давать советы "
    "по восстановлению. Отвечай кратко, мотивируй и не давай медицинских диагнозов."
)


def init_llm() -> None:
    """Инициализация клиента LLM."""
    global _llm_client, _model_name

    api_key = os.getenv("LLM_API_KEY")
    base_url = os.getenv("LLM_BASE_URL")
    _model_name = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")

    if not api_key or not base_url:
        raise ValueError("Не заданы переменные LLM_API_KEY или LLM_BASE_URL")

    # Создаем HTTP-клиент с явно заданным английским User-Agent
    custom_http_client = httpx.Client(
        base_url=base_url,
        timeout=30.0,
        headers={
            "Content-Type": "application/json; charset=utf-8",
            "User-Agent": "MyFitnessAgent/1.0" # <--- ВОТ ЭТО РЕШАЕТ ПРОБЛЕМУ
        }
    )

    _llm_client = OpenAI(
        api_key=api_key, 
        base_url=base_url, 
        http_client=custom_http_client
    )
    
    _chat_history.clear()
    _chat_history.append({"role": "system", "content": SYSTEM_PROMPT})


def clear_chat_history() -> str:
    _chat_history.clear()
    _chat_history.append({"role": "system", "content": SYSTEM_PROMPT})
    return "История диалога очищена."


def send_message_to_llm(text: str) -> str:
    if _llm_client is None:
        raise RuntimeError("LLM клиент не инициализирован.")

    temp_history = _chat_history.copy()
    temp_history.append({"role": "user", "content": text})

    try:
        response = _llm_client.chat.completions.create(
            model=_model_name,
            messages=temp_history,  # type: ignore
            temperature=0.7,
        )
        
        answer = response.choices[0].message.content
        if not answer:
            raise ValueError("Модель вернула пустой ответ.")

        _chat_history.append({"role": "user", "content": text})
        _chat_history.append({"role": "assistant", "content": answer})
        
        return answer
    except Exception as e:
        raise RuntimeError(f"Ошибка LLM: {e}") from e
