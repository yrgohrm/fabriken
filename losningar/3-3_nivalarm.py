from fabriken import start_level, wait

level = start_level("3-3")

liter = level.tank.level

if liter < 200:
    level.low_lamp.on()
elif liter > 800:
    level.high_lamp.on()
else:
    level.ok_lamp.on()
