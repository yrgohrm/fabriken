from fabriken import start_level, wait

level = start_level("0-2")

level.conveyor.start()
wait(3)
level.conveyor.stop()
