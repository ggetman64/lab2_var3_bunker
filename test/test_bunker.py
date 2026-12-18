import pytest
import bunker


# --- Параметризованные тесты describe ---
@pytest.mark.parametrize("room,expected", [
    (bunker.AIRLOCK,  "airlock"),
    (bunker.LIVING,   "living"),
    (bunker.STORAGE,  "storage"),
    (bunker.GENERATOR, "generator"),
    (bunker.COMMAND,  "command"),
    (bunker.EXIT,     "exit"),
    ("unknown_room",  "unknown"),
])
def test_describe_short(room, expected):
    assert bunker.describe(room, short=True) == expected


@pytest.mark.parametrize("room", [bunker.AIRLOCK, bunker.LIVING, bunker.EXIT])
def test_describe_long_nonempty(room):
    assert bunker.describe(room)


# --- move ---
@pytest.mark.parametrize("room,direction,expected", [
    (bunker.AIRLOCK,  bunker.LIVING,    bunker.LIVING),
    (bunker.AIRLOCK,  bunker.EXIT,      bunker.EXIT),
    (bunker.LIVING,   bunker.AIRLOCK,   bunker.AIRLOCK),
    (bunker.LIVING,   bunker.STORAGE,   bunker.STORAGE),
    (bunker.LIVING,   bunker.GENERATOR, bunker.GENERATOR),
    (bunker.STORAGE,  bunker.LIVING,    bunker.LIVING),
    (bunker.GENERATOR, bunker.COMMAND,  bunker.COMMAND),
    (bunker.COMMAND,  bunker.GENERATOR, bunker.GENERATOR),
    (bunker.EXIT,     bunker.AIRLOCK,   bunker.AIRLOCK),
    (bunker.AIRLOCK,  bunker.COMMAND,   None),
    (bunker.STORAGE,  bunker.EXIT,      None),
])
def test_move(room, direction, expected):
    assert bunker.move(room, direction) == expected


# --- room_at ---
@pytest.mark.parametrize("x,y,expected", [
    (0, 0, bunker.STORAGE),
    (1, 0, bunker.LIVING),
    (2, 0, bunker.AIRLOCK),
    (1, 1, bunker.GENERATOR),
    (2, 1, bunker.EXIT),
    (1, 2, bunker.COMMAND),
    (0, 1, None),
    (2, 2, None),
])
def test_room_at(x, y, expected):
    assert bunker.room_at(x, y) == expected


# --- turn_on / check_systems ---
def test_turn_on():
    active = set()
    bunker.turn_on(active, "generator")
    assert "generator" in active


@pytest.mark.parametrize("needed,expected", [
    (["generator", "door"], True),
    (["generator"], True),
    (["generator", "door", "ventilation"], False),
    ([], True),
])
def test_check_systems(needed, expected):
    active = {"generator", "door"}
    assert bunker.check_systems(active, needed) is expected


# --- check_code ---
@pytest.mark.parametrize("code,expected", [
    ("1234", True),
    ("0000", False),
    ("", False),
    ("12345", False),
    ("1234 ", False),
])
def test_check_code(code, expected):
    assert bunker.check_code(code) is expected


# --- ГЕНЕРАТОРЫ СПИСКОВ ---
def test_uppercase_systems_basic():
    result = bunker.uppercase_systems()
    assert result == [s.upper() for s in bunker.systems]
    assert len(result) == len(bunker.systems)


def test_filtered_rooms_simple_condition():
    result = bunker.filtered_rooms()
    assert bunker.COMMAND not in result
    assert bunker.EXIT not in result
    # Все остальные комнаты присутствуют
    assert set(result) == set(bunker.rooms) - {bunker.COMMAND, bunker.EXIT}


def test_all_rooms_with_marker_full_condition():
    result = bunker.all_rooms_with_marker()
    # Длина совпадает с rooms
    assert len(result) == len(bunker.rooms)
    # AIRLOCK заменён на "ВХОД"
    airlock_index = bunker.rooms.index(bunker.AIRLOCK)
    assert result[airlock_index] == "ВХОД"
    # Остальные — в верхнем регистре
    for i, r in enumerate(bunker.rooms):
        if r != bunker.AIRLOCK:
            assert result[i] == r.upper()


def test_room_descriptions_upper_different_length():
    result = bunker.room_descriptions_upper()
    assert len(result) == len(bunker.descriptions)
    assert all(s == s.upper() for s in result)


def test_systems_status_list():
    active = {"generator", "door"}
    result = bunker.systems_status_list(active)
    assert "GENERATOR: ВКЛ" in result
    assert "DOOR: ВКЛ" in result
    assert "LIGHT: выкл" in result
    assert "VENTILATION: выкл" in result


def test_map_labels_short():
    result = bunker.map_labels_short()
    assert len(result) == len(bunker.rooms)
    assert "AIRLOCK" in result
    assert "EXIT" in result


def test_room_descriptions_with_len():
    result = bunker.room_descriptions_with_len()
    assert len(result) == len(bunker.descriptions)
    for s in result:
        assert "[" in s and "]" in s


def test_storage_rooms():
    result = bunker.storage_rooms()
    assert bunker.STORAGE in result
    assert bunker.COMMAND in result
    assert bunker.GENERATOR in result
    assert bunker.AIRLOCK not in result
    assert bunker.EXIT not in result