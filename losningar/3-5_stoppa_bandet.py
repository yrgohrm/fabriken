from fabriken import start_level, wait

level = start_level("3-5")

if level.emergency_stop.is_pressed or not level.gate.is_closed:
    level.warning_lamp.on()
else:
    level.conveyor.start()
