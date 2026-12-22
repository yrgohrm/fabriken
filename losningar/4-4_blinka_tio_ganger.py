from fabriken import start_level, wait

level = start_level("4-4")

for i in range(10):
    level.warning_lamp.on()
    wait(0.5)
    level.warning_lamp.off()
    wait(0.5)

level.done_lamp.on()
