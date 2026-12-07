import sys
import os
"""Точка входа в приложение."""

from pathlib import Path

from dotenv import load_dotenv
from httpx import Client

from src.ai_chat import init_llm
from src.cli import cli
from src.file_storage import init_storage, load_storage, save_storage
from src.tasks import get_trainings, init_trainings


def main() -> None:
    """Запуск приложения с загрузкой, сохранением, HTTP-клиентом и LLM."""
    # 1. Загружаем переменные окружения из .env
    load_dotenv()

    # 2. Инициализируем LLM (если переменные не заданы, выведем предупреждение)
    try:
        init_llm()
    except ValueError as e:
        print(f"Предупреждение: {e}. Команда 'chat' будет недоступна.")

    # 3. Инициализируем хранилище
    init_storage(Path("data", "trainings.json"))

    # 4. Создаем HTTP-клиент для погоды
    with Client(base_url="https://wttr.in", timeout=10.0) as client:
        saved_trainings = load_storage()

        # Если файл поврежден, не перезаписываем его
        if saved_trainings is None:
            saved_trainings = []
            disable_saving = True
        else:
            disable_saving = False

        # 5. Передаем данные в логику
        init_trainings(saved_trainings, client)

        # 6. Запускаем интерфейс
        cli()

        # 7. Сохраняем при выходе
        if not disable_saving:
            save_storage(get_trainings())


if __name__ == "__main__":
    main()
