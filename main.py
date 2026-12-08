"""Точка входа в приложение."""

import os
import sys
from pathlib import Path  # <-- ДОБАВИЛИ ЭТОТ ИМПОРТ

from dotenv import load_dotenv
from httpx import Client

from src.ai_chat import init_llm
from src.cli import cli
from src.file_storage import init_storage, load_storage, save_storage
from src.tasks import get_trainings, init_trainings

# Принудительно включаем UTF-8 для всего процесса (фикс для Windows)
if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
os.environ["PYTHONUTF8"] = "1"


def main() -> None:
    """Запуск приложения с загрузкой, сохранением, HTTP-клиентом и LLM."""
    # 1. Загружаем переменные окружения из .env
    load_dotenv()

    # 2. Инициализируем LLM
    try:
        init_llm()
    except ValueError as e:
        print(f"Предупреждение: {e}. Команда 'chat' будет недоступна.")

    # 3. Инициализируем хранилище
    init_storage(Path("data", "trainings.json"))

    # 4. Создаем HTTP-клиент для погоды
    with Client(base_url="https://wttr.in", timeout=10.0) as client:
        saved_trainings = load_storage()

        if saved_trainings is None:
            saved_trainings = []
            disable_saving = True
        else:
            disable_saving = False

        init_trainings(saved_trainings, client)
        cli()

        if not disable_saving:
            save_storage(get_trainings())


if __name__ == "__main__":
    main()
