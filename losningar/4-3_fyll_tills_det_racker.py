from fabriken import start_level, wait

level = start_level("4-3")

if level.tank.level < 750:
    level.pump.start()
    while level.tank.level < 750:
        wait(0.05)
    level.pump.stop()
