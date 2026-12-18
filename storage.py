# storage.py — работа с текстовыми файлами (JSON + CSV)
import json
import csv
import os


def save_game(path, state):
    """Сохраняет состояние игры в JSON-файл."""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def load_game(path):
    """Загружает состояние игры из JSON-файла.

    Исключения:
        FileNotFoundError — файл не существует;
        ValueError — файл не является корректным JSON-объектом.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"Файл сохранения не найден: {path}")
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Некорректный JSON в файле {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"Ожидался словарь, получено: {type(data).__name__}")
    return data


def save_rooms_csv(path, rooms_data):
    """Сохраняет комнаты в CSV.

    rooms_data — список кортежей (name, desc, x, y).
    """
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["name", "desc", "x", "y"])
        for row in rooms_data:
            writer.writerow(row)


def load_rooms_csv(path):
    """Загружает комнаты из CSV. Возвращает список словарей."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"Файл комнат не найден: {path}")
    with open(path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        return [dict(row) for row in reader]


def save_log_csv(path, entries):
    """Сохраняет журнал событий в CSV (один столбец `event`)."""
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["event"])
        for entry in entries:
            writer.writerow([entry])


def load_log_csv(path):
    """Загружает журнал событий из CSV."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"Журнал не найден: {path}")
    with open(path, "r", encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    if not rows:
        return []
    return [row[0] for row in rows[1:] if row]