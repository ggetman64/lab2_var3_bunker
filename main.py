# Лабораторная 3 + 5: подземный бункер (функциональный стиль)
import random
import bunker
import storage

random.seed(42)

# ---------- СОСТОЯНИЕ ИГРЫ ----------
current_room      = bunker.AIRLOCK
battery           = 100
health            = 100
batteries         = 0
has_note          = False
storage_batteries = 2
command_note      = True
event_log         = []          # журнал событий (для log / export)

SAVE_PATH  = "save.json"
LOG_PATH   = "log.csv"


def is_power_on():
    return "generator" in bunker.active


def is_code_entered():
    return "door" in bunker.active


def is_door_open():
    return bunker.check_systems(bunker.active, ["generator", "door"])


# ---------- СЕРИАЛИЗАЦИЯ СОСТОЯНИЯ ----------
def get_state():
    """Возвращает словарь состояния игры для сохранения в JSON."""
    return {
        "current_room": current_room,
        "battery": battery,
        "health": health,
        "batteries": batteries,
        "has_note": has_note,
        "storage_batteries": storage_batteries,
        "command_note": command_note,
        "active": sorted(bunker.active),
        "log": list(event_log),
    }


def set_state(state):
    """Восстанавливает состояние игры из словаря."""
    global current_room, battery, health, batteries
    global has_note, storage_batteries, command_note, event_log
    current_room      = state.get("current_room", bunker.AIRLOCK)
    battery           = state.get("battery", 100)
    health            = state.get("health", 100)
    batteries         = state.get("batteries", 0)
    has_note          = state.get("has_note", False)
    storage_batteries = state.get("storage_batteries", 2)
    command_note      = state.get("command_note", True)
    bunker.active.clear()
    bunker.active.update(state.get("active", []))
    event_log = list(state.get("log", []))


# ---------- ОТРИСОВКА ----------
def draw_map():
    W = 16
    border = "+" + ("-" * W + "+") * 3
    rows = [border]
    for row in range(3):
        line = "|"
        for col in range(3):
            room = bunker.room_at(col, row)
            if room is None:
                inner = " " * W
            elif room == current_room:
                inner = ("[" + bunker.describe(room, short=True) + "]").center(W)
            else:
                inner = bunker.describe(room, short=True).center(W)
            line += inner + "|"
        rows.append(line)
        rows.append(border)
    return "\n".join(rows)


def room_items():
    items = []
    if current_room == bunker.STORAGE and storage_batteries > 0:
        items += ["батарейка"] * storage_batteries
    if current_room == bunker.COMMAND and command_note:
        items.append("записка")
    return ", ".join(items)


def inventory_string():
    """Список инвентаря через list comprehension."""
    items = (
        [f"батарейка x{batteries}"] if batteries > 0 else []
    ) + (
        ["записка"] if has_note else []
    )
    return ", ".join(items) if items else "пусто"


def show_screen(message=""):
    print("\n" + "=" * 60)
    print(draw_map())
    print("=" * 60)
    print(f"Вы в комнате: {current_room.upper()} ({bunker.describe(current_room)})")

    items = room_items()
    if items:
        print("Предметы здесь: " + items)

    if current_room == bunker.EXIT:
        status = "ОТКРЫТА" if is_door_open() else "ЗАКРЫТА"
        print("Статус гермодвери: " + status)

    print("-" * 60)
    power_str = "ВКЛ" if is_power_on() else "выкл"
    print(f"Питание: {power_str} | Фонарик: {battery}% | HP: {health} | Инвентарь: {inventory_string()}")
    print("-" * 60)

    if message:
        print(message)
        print("=" * 60)

    print("Команды: help | look | go <комната> | take <предмет> | use <предмет> "
          "| code <число> | systems | rooms | save | load | log | export | exit")
    print("=" * 60)


# ---------- СЛУЧАЙНЫЕ СОБЫТИЯ ----------
def apply_random_event():
    global battery, health
    event = bunker.random_event()
    if event == "light":
        battery = max(0, battery - 10)
        return "Свет мигнул! Фонарик теряет заряд (-10%)."
    if event == "medkit":
        health = min(100, health + 20)
        return "Вы нашли аптечку! Здоровье +20."
    if event == "alarm":
        return "Ложная тревога! Сирена, но всё в порядке."
    return ""


# ---------- ОБРАБОТЧИКИ КОМАНД ----------
def handle_move(arg):
    global current_room, battery
    new_room = bunker.move(current_room, arg)
    if new_room is None:
        return "Нельзя туда пройти."

    if new_room == bunker.EXIT:
        if is_door_open():
            return "WIN"
        return "Дверь заперта. Нужно включить питание и ввести код."

    if battery < 10:
        return "Фонарик разряжен! Используйте батарейку."

    battery -= 10
    current_room = new_room
    msg = f"Вы перешли в комнату: {arg}. (Заряд: {battery}%)"

    event_msg = apply_random_event()
    if event_msg:
        msg += "\n" + event_msg
    return msg


def handle_take(arg):
    global batteries, has_note, storage_batteries, command_note
    if arg == "батарейка":
        if current_room == bunker.STORAGE and storage_batteries > 0:
            storage_batteries -= 1
            batteries += 1
            return "Вы взяли: батарейка."
        return "Здесь нет батарейки."
    if arg == "записка":
        if current_room == bunker.COMMAND and command_note:
            command_note = False
            has_note = True
            return "Вы взяли: записка."
        return "Здесь нет записки."
    return "Здесь нет такого предмета."


def handle_use(arg):
    global battery, batteries, health, storage_batteries
    if arg == "батарейка":
        if batteries > 0:
            batteries -= 1
            battery = min(100, battery + 30)
            return f"Батарейка использована. Заряд: {battery}%"
        if current_room == bunker.STORAGE and storage_batteries > 0:
            storage_batteries -= 1
            battery = min(100, battery + 30)
            return f"Вы подобрали и использовали батарейку. Заряд: {battery}%"
        return "У вас нет батарейки."
    if arg == "switch":
        if current_room == bunker.GENERATOR:
            bunker.turn_on(bunker.active, "generator")
            return "Вы дёрнули рубильник. Питание включено!"
        return "Рубильник находится в генераторной."
    if arg == "записка":
        if has_note or current_room == bunker.COMMAND:
            return "В записке написано: КОД = 1234"
        return "У вас нет записки."
    return "Нельзя использовать этот предмет."


def check_game_over():
    if battery >= 10:
        return False
    if batteries > 0:
        return False
    if current_room == bunker.STORAGE and storage_batteries > 0:
        return False
    if current_room == bunker.EXIT:
        return False
    return True


# ---------- ГЛАВНЫЙ ЦИКЛ ----------
def run():
    show_screen("ЦЕЛЬ: Включите питание, узнайте код и выйдите из бункера.")

    while True:
        cmd = input("> ").strip().lower()
        if not cmd:
            continue

        verb, _, arg = cmd.partition(" ")
        arg = arg.strip()
        msg = ""

        if verb == "help":
            msg = bunker.show_help()
        elif verb == "look":
            msg = "Вы осмотрелись. " + bunker.describe(current_room)
        elif verb == "go":
            msg = handle_move(arg)
            if msg == "WIN":
                show_screen("*** ПОБЕДА! Вы открыли гермодверь и вышли из бункера! ***")
                break
        elif verb == "take":
            msg = handle_take(arg)
        elif verb == "use":
            msg = handle_use(arg)
        elif verb == "code":
            if not arg.isdigit():
                msg = "Ошибка: код должен состоять только из цифр!"
            elif bunker.check_code(arg):
                bunker.turn_on(bunker.active, "door")
                msg = "Код верный! Дверь разблокирована. Идите на exit."
            else:
                msg = "Неверный код."
        elif verb == "systems":
            msg = "Системы: " + ", ".join(bunker.uppercase_systems())
        elif verb == "rooms":
            msg = "Доступные комнаты: " + ", ".join(bunker.filtered_rooms())

        # --- НОВЫЕ КОМАНДЫ ЛР5 ---
        elif verb == "save":
            try:
                storage.save_game(SAVE_PATH, get_state())
                msg = f"Игра сохранена в {SAVE_PATH}."
            except OSError as exc:
                msg = f"Ошибка сохранения: {exc}"
        elif verb == "load":
            try:
                set_state(storage.load_game(SAVE_PATH))
                msg = f"Игра загружена из {SAVE_PATH}."
            except (FileNotFoundError, ValueError, OSError) as exc:
                msg = f"Ошибка загрузки: {exc}"
        elif verb == "log":
            if not event_log:
                msg = "Журнал пуст."
            else:
                tail = event_log[-10:]
                msg = "Последние события:\n" + "\n".join(f"  {i+1}. {e}" for i, e in enumerate(tail))
        elif verb == "export":
            try:
                storage.save_log_csv(LOG_PATH, event_log)
                msg = f"Журнал экспортирован в {LOG_PATH} ({len(event_log)} записей)."
            except OSError as exc:
                msg = f"Ошибка экспорта: {exc}"
        # --- КОНЕЦ НОВЫХ КОМАНД ---

        elif verb == "exit":
            print("Вы вышли из игры. До встречи!")
            break
        else:
            msg = "Некорректная команда. Введите help."

        # Пишем в журнал
        event_log.append(f"> {cmd}")
        if msg and msg != "WIN":
            event_log.append(msg.splitlines()[0])

        show_screen(msg)

        if check_game_over():
            show_screen("Фонарик окончательно сел. Вы остались в темноте... ИГРА ПРОИГРАНА.")
            break


if __name__ == "__main__":
    run()