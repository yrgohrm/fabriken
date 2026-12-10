from fabriken import run_plc


def ma_to_liters(ma):
    return (ma - 4) / 16 * 1000


def scan(io, mem):
    # Kabelbrott: en 4–20 mA-givare ger aldrig under 4 mA när den fungerar
    cable_ok = io.level_sensor >= 3.5
    if not cable_ok:
        mem.alarm = True

    # Pumpfel: startsignal men ingen återkoppling på 2 sekunder
    if io.pump and not io.pump_running:
        if not mem.waiting:
            mem.waiting = True
            mem.t0 = io.time
        elif io.time - mem.t0 > 2:
            mem.alarm = True
    else:
        mem.waiting = False

    if io.reset_button and cable_ok:
        mem.alarm = False

    liters = ma_to_liters(io.level_sensor)
    if mem.alarm:
        io.pump = False
    elif liters < 300:
        io.pump = True
    elif liters > 700:
        io.pump = False

    io.alarm_lamp = mem.alarm


run_plc("7-1", scan)
