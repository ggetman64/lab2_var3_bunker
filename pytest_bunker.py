import bunker
import main

def test_turn_on():
    active = set()
    bunker.turn_on(active, "generator")
    assert "generator" in active

def test_describe():
    assert bunker.describe(bunker.AIRLOCK, short=True) == "airlock"
    assert bunker.describe("unknown_room") == "unknown"

def test_filtered_rooms():
    result = bunker.filtered_rooms()
    assert bunker.COMMAND not in result
    assert bunker.EXIT not in result

def test_check_code():
    assert bunker.check_code("1234") is True
    assert bunker.check_code("0000") is False

def test_main_inventory():
    main.batteries = -5 
    assert main.inventory_string() == "пусто" 