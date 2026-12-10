from fabriken import start_level, wait

level = start_level("3-1")

if level.gate.is_closed:
    level.green_lamp.on()
else:
    level.red_lamp.on()
