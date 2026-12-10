from fabriken import run_plc


def scan(io, mem):
    io.conveyor = True

    # Positiv flank: givaren är True nu men var False i förra scanningen
    if io.sensor and not mem.sensor_before:
        mem.count = mem.count + 1
    mem.sensor_before = io.sensor

    if io.reset_button:
        mem.count = 0

    io.counter_display = mem.count


run_plc("5-2", scan)
