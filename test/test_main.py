import pytest
import bunker
import main
import storage


def test_start_state(reset_main):
    assert main.current_room == bunker.AIRLOCK
    assert main.battery == 100
    assert main.health == 100


def test_inventory_string_empty(reset_main):
    main.batteries = 0
    main.has_note = False
    assert main.inventory_string() == "пусто"


def test_inventory_string_with_items(reset_main):
    main.batteries = 2
    main.has_note = True
    s = main.inventory_string()
    assert "батарейка x2" in s
    assert "записка" in s


def test_inventory_string_negative_batteries(reset_main):
    main.batteries = -5
    main.has_note = False
    assert main.inventory_string() == "пусто"


def test_get_state_set_state_roundtrip(reset_main):
    main.current_room = bunker.GENERATOR
    main.battery = 70
    main.health = 80
    main.batteries = 3
    main.has_note = True
    main.storage_batteries = 1
    main.command_note = False
    bunker.turn_on(bunker.active, "generator")

    state = main.get_state()

    # Сбрасываем всё
    main.current_room = bunker.AIRLOCK
    main.battery = 100
    main.health = 100
    main.batteries = 0
    main.has_note = False
    main.storage_batteries = 2
    main.command_note = True
    bunker.active.clear()

    main.set_state(state)

    assert main.current_room == bunker.GENERATOR
    assert main.battery == 70
    assert main.health == 80
    assert main.batteries == 3
    assert main.has_note is True
    assert main.storage_batteries == 1
    assert main.command_note is False
    assert "generator" in bunker.active


def test_save_load_integration(reset_main, tmp_path):
    """Интеграционный тест: сохранение → сброс → загрузка."""
    main.current_room = bunker.STORAGE
    main.battery = 55
    main.batteries = 2
    bunker.turn_on(bunker.active, "door")

    save_file = tmp_path / "save.json"
    storage.save_game(save_file, main.get_state())

    # Сброс
    main.current_room = bunker.AIRLOCK
    main.battery = 100
    main.batteries = 0
    bunker.active.clear()

    main.set_state(storage.load_game(save_file))

    assert main.current_room == bunker.STORAGE
    assert main.battery == 55
    assert main.batteries == 2
    assert "door" in bunker.active


def test_load_corrupt_file_raises_value_error(tmp_path):
    path = tmp_path / "corrupt.json"
    path.write_text("not json at all", encoding="utf-8")
    with pytest.raises(ValueError):
        storage.load_game(path)


def test_load_missing_file_raises_filenotfound(tmp_path):
    path = tmp_path / "missing.json"
    with pytest.raises(FileNotFoundError):
        storage.load_game(path)


@pytest.mark.parametrize("room,direction", [
    (bunker.AIRLOCK, "living"),
    (bunker.LIVING, "storage"),
    (bunker.GENERATOR, "command"),
])
def test_move_through_bunker(reset_main, room, direction):
    """Интеграционный тест: переходы в main через bunker.move."""
    main.current_room = room
    msg = main.handle_move(direction)
    assert "Нельзя" not in msg
    assert main.current_room == direction