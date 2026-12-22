from fabriken import start_level, wait

level = start_level("1-2")

level.power_lamp.on()
wait(1)
level.heat_lamp.on()
wait(1)
level.ready_lamp.on()
