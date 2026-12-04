"""Точка входа в приложение."""

from pathlib import Path

from httpx import Client

from src.cli import cli
from src.file_storage import init_storage, load_storage, save_storage
from src.tasks import get_trainings, init_trainings


def main() -> None:
    """Запуск приложения с загрузкой, сохранением и HTTP-клиентом."""
    init_storage(Path("data", "trainings.json"))

    # Создаем HTTP-клиент на время работы программы
    with Client(base_url="https://wttr.in", timeout=10.0) as client:
        saved_trainings = load_storage()

        # Если файл поврежден, не перезаписываем его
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
