from fabriken import start_level, wait

level = start_level("4-1")

level.conveyor.start()
for i in range(5):
    level.sensor.wait_for_box()
    level.counter_display.show(i + 1)
level.conveyor.stop()
