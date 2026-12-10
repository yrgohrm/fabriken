from fabriken import run_plc

# Steg: 0 = står still, 1 = öppnar, 2 = stänger
STILL, OPENING, CLOSING = 0, 1, 2


def scan(io, mem):
    if mem.step == STILL:
        if io.open_button and not io.door_is_open:
            mem.step = OPENING
        elif io.close_button and not io.door_is_closed and not io.obstacle:
            mem.step = CLOSING

    elif mem.step == OPENING:
        if io.door_is_open:
            mem.step = STILL

    elif mem.step == CLOSING:
        if io.obstacle:
            mem.step = OPENING  # något i vägen – öppna igen
        elif io.door_is_closed:
            mem.step = STILL

    io.door_motor_up = mem.step == OPENING
    io.door_motor_down = mem.step == CLOSING
    io.warning_lamp = mem.step != STILL


run_plc("6-2", scan)
