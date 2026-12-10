from fabriken import run_plc


def regulate(level, pump_on):
    """Hysteres: returnerar om pumpen ska gå."""
    if level < 300:
        pump_on = True
    if level > 700:
        pump_on = False
    return pump_on


def scan(io, mem):
    io.pump_1 = regulate(io.level_1, io.pump_1)
    io.pump_2 = regulate(io.level_2, io.pump_2)
    io.pump_3 = regulate(io.level_3, io.pump_3)

    levels = [io.level_1, io.level_2, io.level_3]
    io.average_display = sum(levels) / len(levels)


run_plc("7-2", scan)
