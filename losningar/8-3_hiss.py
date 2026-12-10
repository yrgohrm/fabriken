from fabriken import run_plc


def floor_now(io):
    if io.at_floor_1:
        return 1
    if io.at_floor_2:
        return 2
    if io.at_floor_3:
        return 3
    return None


def scan(io, mem):
    if not mem.started:
        mem.started = True
        mem.calls = []
        mem.last = 1

    for k, pressed in ((1, io.call_1), (2, io.call_2), (3, io.call_3)):
        if pressed and k not in mem.calls:
            mem.calls.append(k)

    here = floor_now(io)
    if here is not None:
        mem.last = here

    up = down = False
    if io.time < mem.wait_until:
        pass  # står vid en våning med öppna dörrar
    elif mem.calls:
        target = mem.calls[0]
        if here == target:
            mem.calls.pop(0)  # framme – stå still en sekund
            mem.wait_until = io.time + 1
        elif target > mem.last or (target == mem.last and mem.going_down):
            up = True
        else:
            down = True
    mem.going_down = down

    io.elevator_up = up
    io.elevator_down = down
    io.floor_display = mem.last


run_plc("8-3", scan)
