from fabriken import start_level, wait

level = start_level("0-3")

level.warning_lamp.on()
wait(0.5)
level.warning_lamp.off()
wait(0.5)
level.warning_lamp.on()
wait(0.5)
level.warning_lamp.off()
wait(0.5)
level.warning_lamp.on()
wait(0.5)
level.warning_lamp.off()
