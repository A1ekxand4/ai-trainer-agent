"""Запуск main.py как скрипта для проверки покрытия."""

import subprocess
import sys
from pathlib import Path


def test_main_runs_as_script() -> None:
    """Тест: запускаем main.py, подаем команду exit, проверяем код возврата."""
    root_dir = Path(__file__).parent.parent
    main_script = root_dir / "main.py"

    process = subprocess.run(
        [sys.executable, str(main_script)],
        input="exit\n",
        capture_output=True,
        text=True,
        cwd=str(root_dir),
        timeout=5,
    )

    assert process.returncode == 0
