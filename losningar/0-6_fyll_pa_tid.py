from fabriken import start_level, wait

level = start_level("0-6")

level.pump.start()
wait(5)
level.pump.stop()
level.done_lamp.on()
