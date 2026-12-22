from fabriken import start_level, wait

level = start_level("4-5")

level.conveyor.start()
for kartong in range(3):
    for lada in range(6):
        level.carton.wait_for_box()
    level.conveyor.stop()
    level.carton.replace()
    if kartong < 2:
        level.conveyor.start()
