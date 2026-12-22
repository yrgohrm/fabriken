from fabriken import start_level, wait

level = start_level("5-5")


def fill(pump, tank, target):
    if tank.level < target:
        pump.start()
        while tank.level < target:
            wait(0.05)
        pump.stop()


fill(level.pump_1, level.tank_1, 300)
fill(level.pump_2, level.tank_2, 500)
fill(level.pump_3, level.tank_3, 800)
