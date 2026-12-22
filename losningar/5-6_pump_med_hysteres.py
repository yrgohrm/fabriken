from fabriken import start_level, wait

level = start_level("5-6")


def pump_should_run(liters, running):
    """Returnerar True om pumpen ska gå. running = går den just nu?"""
    if liters < 300:
        return True
    if liters > 700:
        return False
    return running  # mellan gränserna: fortsätt som förut


while True:
    if pump_should_run(level.tank.level, level.pump.is_running):
        level.pump.start()
    else:
        level.pump.stop()

    if level.tank.level < 200:
        level.alarm_lamp.on()
    else:
        level.alarm_lamp.off()

    wait(0.05)
