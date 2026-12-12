# Тесты модуля bunker.py
import bunker


# ---------- МНОЖЕСТВА: turn_on ----------
def test_turn_on():
    active = set()
    result = bunker.turn_on(active, "generator")
    assert "generator" in result
    assert "generator" in active

    # повторное добавление не создаёт дубликата
    bunker.turn_on(active, "generator")
    assert len(active) == 1

    # можно добавить несколько систем
    bunker.turn_on(active, "door")
    assert active == {"generator", "door"}


# ---------- check_systems ----------
def test_check_systems():
    active = {"generator", "door"}

    assert bunker.check_systems(active, ["generator"]) is True
    assert bunker.check_systems(active, ["generator", "door"]) is True
    assert bunker.check_systems(active, ["light"]) is False
    assert bunker.check_systems(active, ["generator", "light"]) is False
    # пустой список требований — всегда True
    assert bunker.check_systems(set(), []) is True


# ---------- СЛОВАРЬ descriptions ----------
def test_describe():
    assert bunker.describe(bunker.AIRLOCK) == "Шлюз. Вход в бункер."
    assert bunker.describe(bunker.GENERATOR) == "Генераторная. Тут есть рубильник."
    # короткие имена
    assert bunker.describe(bunker.AIRLOCK, short=True) == "airlock"
    assert bunker.describe(bunker.COMMAND, short=True) == "command"
    # неизвестная комната
    assert bunker.describe("unknown_room") == "unknown"


# ---------- ГЕНЕРАТОР СПИСКА С УСЛОВИЕМ ----------
def test_filtered_rooms():
    result = bunker.filtered_rooms()

    assert bunker.COMMAND not in result
    assert bunker.EXIT not in result
    assert bunker.AIRLOCK in result
    assert bunker.STORAGE in result
    assert len(result) == len(bunker.rooms) - 2


# ---------- ДОПОЛНИТЕЛЬНЫЕ ТЕСТЫ ----------
def test_uppercase_systems():
    result = bunker.uppercase_systems()
    assert len(result) == len(bunker.systems)
    assert all(s == s.upper() for s in result)
    assert "LIGHT" in result


def test_move():
    assert bunker.move(bunker.AIRLOCK, bunker.LIVING) == bunker.LIVING
    assert bunker.move(bunker.LIVING, bunker.AIRLOCK) == bunker.AIRLOCK
    assert bunker.move(bunker.GENERATOR, bunker.COMMAND) == bunker.COMMAND
    # несуществующий переход
    assert bunker.move(bunker.STORAGE, bunker.GENERATOR) is None


def test_check_code():
    assert bunker.check_code("1234") is True
    assert bunker.check_code("0000") is False


import main # Подключаем main.py

def test_main_inventory():
    main.batteries = -5 
    assert main.inventory_string() == "пусто"  