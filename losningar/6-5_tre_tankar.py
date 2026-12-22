from fabriken import start_level, wait

level = start_level("6-5")


def pump_should_run(liters, running):
    """Returnerar True om pumpen ska gå. running = går den just nu?"""
    if liters < 300:
        running = True
    if liters > 700:
        running = False  # fel 1: här stod ==
    return running


def control(pump, run):
    """Startar eller stoppar en pump."""
    if run:
        pump.start()
    else:
        pump.stop()


while True:
    control(level.pump_1, pump_should_run(level.tank_1.level, level.pump_1.is_running))
    control(level.pump_2, pump_should_run(level.tank_2.level, level.pump_2.is_running))  # fel 2: pump_1
    control(level.pump_3, pump_should_run(level.tank_3.level, level.pump_3.is_running))  # fel 3: tank_1

    levels = [level.tank_1.level, level.tank_2.level, level.tank_3.level]
    level.average_display.show(sum(levels) / len(levels))

    wait(0.05)
