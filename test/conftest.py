import os
import sys
import pytest

# Добавляем корень проекта в sys.path, чтобы import bunker / storage / main работали
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


@pytest.fixture
def sample_state():
    """Пример состояния игры для тестов сохранения."""
    return {
        "current_room": "airlock",
        "battery": 100,
        "health": 100,
        "batteries": 0,
        "has_note": False,
        "storage_batteries": 2,
        "command_note": True,
        "active": [],
        "log": [],
    }


@pytest.fixture
def reset_main():
    """Сброс глобального состояния main перед тестом."""
    import main
    import bunker

    main.current_room = bunker.AIRLOCK
    main.battery = 100
    main.health = 100
    main.batteries = 0
    main.has_note = False
    main.storage_batteries = 2
    main.command_note = True
    main.event_log = []
    bunker.active.clear()
    yield