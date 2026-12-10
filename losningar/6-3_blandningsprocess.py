from fabriken import run_plc

# Steg: 0 = vänta på start, 1 = fyll A, 2 = fyll B, 3 = rör om, 4 = töm


def scan(io, mem):
    if mem.step == 0:
        if io.start_button:
            mem.step = 1
    elif mem.step == 1:
        if io.tank_level >= 300:
            mem.step = 2
    elif mem.step == 2:
        if io.tank_level >= 600:
            mem.step = 3
            mem.t0 = io.time
    elif mem.step == 3:
        if io.time - mem.t0 >= 5:
            mem.step = 4
    elif mem.step == 4:
        if io.tank_level < 1:
            mem.step = 0
            mem.done = True

    if mem.step == 1:
        mem.done = False

    io.pump_a = mem.step == 1
    io.pump_b = mem.step == 2
    io.mixer = mem.step == 3
    io.drain = mem.step == 4
    io.done_lamp = mem.done


run_plc("6-3", scan)
