# Модуль предметной области: комнаты, переходы, код, случайные события.
import random

# ---------- КОНСТАНТЫ ----------
AIRLOCK   = "airlock"
LIVING    = "living"
STORAGE   = "storage"
GENERATOR = "generator"
COMMAND   = "command"
EXIT      = "exit"

SECRET_CODE = "1234"

# ---------- СПИСКИ ----------
rooms   = [AIRLOCK, LIVING, STORAGE, GENERATOR, COMMAND, EXIT]
systems = ["light", "generator", "door", "ventilation"]

# ---------- СЛОВАРИ ----------
short_names = {
    AIRLOCK:   "airlock",
    LIVING:    "living",
    STORAGE:   "storage",
    GENERATOR: "generator",
    COMMAND:   "command",
    EXIT:      "exit",
}

descriptions = {
    AIRLOCK:   "Шлюз. Вход в бункер.",
    LIVING:    "Жилой блок. Пахнет пылью.",
    STORAGE:   "Склад с припасами.",
    GENERATOR: "Генераторная. Тут есть рубильник.",
    COMMAND:   "Командный пункт.",
    EXIT:      "Гермодверь на поверхность.",
}

# Словарь переходов: (откуда, куда) -> новая комната
transitions = {
    (AIRLOCK,  LIVING):    LIVING,
    (AIRLOCK,  EXIT):      EXIT,
    (LIVING,   AIRLOCK):   AIRLOCK,
    (LIVING,   STORAGE):   STORAGE,
    (LIVING,   GENERATOR): GENERATOR,
    (STORAGE,  LIVING):    LIVING,
    (GENERATOR, LIVING):   LIVING,
    (GENERATOR, COMMAND):  COMMAND,
    (COMMAND,  GENERATOR): GENERATOR,
    (EXIT,     AIRLOCK):   AIRLOCK,
}

# Координатная сетка 3x3 -> комната
grid = {
    (0, 0): STORAGE,
    (1, 0): LIVING,
    (2, 0): AIRLOCK,
    (1, 1): GENERATOR,
    (2, 1): EXIT,
    (1, 2): COMMAND,
}

# ---------- МНОЖЕСТВО ----------
active = set()


# ---------- ФУНКЦИИ ----------
def describe(room, short=False):
    """Возвращает описание комнаты. short=True — короткое имя."""
    if short:
        return short_names.get(room, "unknown")
    return descriptions.get(room, "unknown")


def move(room, direction):
    """Возвращает новую комнату или None, если перехода нет."""
    return transitions.get((room, direction))


def room_at(x, y):
    """Комната по координатам сетки 3x3 (или None)."""
    return grid.get((x, y))


def turn_on(active_set, name):
    """Включает систему (добавляет имя в множество active)."""
    active_set.add(name)
    return active_set


def check_systems(active_set, needed):
    """True, если все системы из списка needed включены."""
    return all(s in active_set for s in needed)


def check_code(code):
    """Проверяет код гермодвери."""
    return code == SECRET_CODE


def show_help():
    return (
        "Доступные команды:\n"
        "  help           - эта справка\n"
        "  look           - осмотреться\n"
        "  go <комната>   - перейти в комнату\n"
        "  take <предмет> - взять предмет\n"
        "  use <предмет>  - использовать предмет\n"
        "  code <число>   - ввести код\n"
        "  systems        - список систем (верхний регистр)\n"
        "  rooms          - список доступных комнат\n"
        "  save           - сохранить игру (JSON)\n"
        "  load           - загрузить игру (JSON)\n"
        "  log            - показать последние события\n"
        "  export         - экспортировать журнал в CSV\n"
        "  exit           - выйти из игры"
    )


# ---------- ГЕНЕРАТОРЫ СПИСКОВ ----------
def uppercase_systems():
    """Базовый генератор: все системы в верхнем регистре."""
    return [s.upper() for s in systems]


def filtered_rooms():
    """Генератор с простым условием: комнаты кроме командной и выхода."""
    return [r for r in rooms if r not in (COMMAND, EXIT)]


def all_rooms_with_marker():
    """Генератор с полным условием (if-else), длина та же, что у rooms."""
    return [r.upper() if r != AIRLOCK else "ВХОД" for r in rooms]


def room_descriptions_upper():
    """Генератор другой длины: только описания в верхнем регистре."""
    return [d.upper() for d in descriptions.values()]


# --- Новые генераторы для ЛР5 ---
def systems_status_list(active_set):
    """Полное условие if-else: список строк вида 'GENERATOR: ВКЛ' / 'LIGHT: выкл'."""
    return [f"{s.upper()}: {'ВКЛ' if s in active_set else 'выкл'}" for s in systems]


def map_labels_short():
    """Разная длина (равна rooms): короткие подписи для карты."""
    return [short_names[r].upper() for r in rooms]


def room_descriptions_with_len():
    """Разная длина: описания с указанием длины строки."""
    return [f"{d} [{len(d)}]" for d in descriptions.values()]


def storage_rooms():
    """Простое условие: комнаты, где могут лежать предметы."""
    return [r for r in rooms if r in (STORAGE, COMMAND, GENERATOR)]


# ---------- СЛУЧАЙНЫЕ СОБЫТИЯ ----------
def random_event():
    r = random.random()
    if r < 0.15: return "light"
    if r < 0.30: return "medkit"
    if r < 0.40: return "alarm"
    return None