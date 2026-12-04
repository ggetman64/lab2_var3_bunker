# Модуль предметной области: комнаты, переходы, код, случайные события.
import random

AIRLOCK   = "airlock"
LIVING    = "living"
STORAGE   = "storage"
GENERATOR = "generator"
COMMAND   = "command"
EXIT      = "exit"

SECRET_CODE = "1234"


def describe(room, short=False):
    """Возвращает описание комнаты. short=True — короткое имя."""
    if room == AIRLOCK:
        return "Шлюз" if short else "Шлюз. Вход в бункер."
    if room == LIVING:
        return "Жилой блок" if short else "Жилой блок. Пахнет пылью."
    if room == STORAGE:
        return "Склад" if short else "Склад с припасами."
    if room == GENERATOR:
        return "Генераторная" if short else "Генераторная. Тут есть рубильник."
    if room == COMMAND:
        return "Командный пункт" if short else "Командный пункт."
    if room == EXIT:
        return "Выход" if short else "Гермодверь на поверхность."
    return "Неизвестная комната"


def move(room, direction):
    """Возвращает новую комнату или None, если перехода нет."""
    if room == AIRLOCK:
        if direction == LIVING: return LIVING
        if direction == EXIT:   return EXIT
    if room == LIVING:
        if direction == AIRLOCK:   return AIRLOCK
        if direction == STORAGE:   return STORAGE
        if direction == GENERATOR: return GENERATOR
    if room == STORAGE:
        if direction == LIVING: return LIVING
    if room == GENERATOR:
        if direction == LIVING:  return LIVING
        if direction == COMMAND: return COMMAND
    if room == COMMAND:
        if direction == GENERATOR: return GENERATOR
    if room == EXIT:
        if direction == AIRLOCK: return AIRLOCK
    return None


def check_code(code):
    """Проверяет код гермодвери."""
    return code == SECRET_CODE


def show_help():
    """Возвращает строку со справкой по командам."""
    return (
        "Доступные команды:\n"
        "  help           - эта справка\n"
        "  look           - осмотреться\n"
        "  go <комната>   - перейти в комнату\n"
        "  take <предмет> - взять предмет\n"
        "  use <предмет>  - использовать предмет\n"
        "  code <число>   - ввести код\n"
        "  exit           - выйти из игры"
    )


def room_at(x, y):
    """Комната по координатам сетки 3x3 (или None)."""
    if x == 0 and y == 0: return STORAGE
    if x == 1 and y == 0: return LIVING
    if x == 2 and y == 0: return AIRLOCK
    if x == 1 and y == 1: return GENERATOR
    if x == 2 and y == 1: return EXIT
    if x == 1 and y == 2: return COMMAND
    return None


def random_event():
    """Возвращает идентификатор случайного события или None."""
    r = random.random()
    if r < 0.15: return "light"     # отключение света
    if r < 0.30: return "medkit"    # находка аптечки
    if r < 0.40: return "alarm"     # ложная тревога
    return None