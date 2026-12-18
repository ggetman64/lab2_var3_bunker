import json
import pytest
import storage


# --- JSON: save_game / load_game ---
def test_save_and_load_game(tmp_path, sample_state):
    path = tmp_path / "save.json"
    storage.save_game(path, sample_state)
    loaded = storage.load_game(path)
    assert loaded == sample_state


def test_load_game_missing_file_raises(tmp_path):
    path = tmp_path / "nonexistent.json"
    with pytest.raises(FileNotFoundError):
        storage.load_game(path)


def test_load_game_invalid_json_raises(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("{not valid json", encoding="utf-8")
    with pytest.raises(ValueError):
        storage.load_game(path)


def test_load_game_non_dict_json_raises(tmp_path):
    path = tmp_path / "list.json"
    path.write_text("[1, 2, 3]", encoding="utf-8")
    with pytest.raises(ValueError):
        storage.load_game(path)


def test_save_game_unicode(tmp_path):
    """Проверяем, что кириллица сохраняется в UTF-8."""
    path = tmp_path / "save.json"
    state = {"room": "шлюз", "message": "Привет"}
    storage.save_game(path, state)
    loaded = storage.load_game(path)
    assert loaded == state
    # Проверяем, что в файле действительно UTF-8
    raw = path.read_text(encoding="utf-8")
    assert "шлюз" in raw


# --- CSV: log ---
def test_save_and_load_log_csv(tmp_path):
    path = tmp_path / "log.csv"
    entries = ["событие 1", "событие 2", "событие 3"]
    storage.save_log_csv(path, entries)
    assert storage.load_log_csv(path) == entries


def test_load_log_csv_missing_file_raises(tmp_path):
    path = tmp_path / "no_log.csv"
    with pytest.raises(FileNotFoundError):
        storage.load_log_csv(path)


def test_save_log_csv_empty(tmp_path):
    path = tmp_path / "empty.csv"
    storage.save_log_csv(path, [])
    assert storage.load_log_csv(path) == []


# --- CSV: rooms ---
def test_save_and_load_rooms_csv(tmp_path):
    path = tmp_path / "rooms.csv"
    rooms_data = [
        ("airlock", "Шлюз", 2, 0),
        ("storage", "Склад", 0, 0),
    ]
    storage.save_rooms_csv(path, rooms_data)
    loaded = storage.load_rooms_csv(path)
    assert len(loaded) == 2
    assert loaded[0]["name"] == "airlock"
    assert loaded[0]["desc"] == "Шлюз"
    assert loaded[0]["x"] == "2"
    assert loaded[1]["name"] == "storage"


def test_load_rooms_csv_missing_file_raises(tmp_path):
    path = tmp_path / "no_rooms.csv"
    with pytest.raises(FileNotFoundError):
        storage.load_rooms_csv(path)