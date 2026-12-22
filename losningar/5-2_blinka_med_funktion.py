from fabriken import start_level, wait

level = start_level("5-2")


def blink(lamp, times):
    for i in range(times):
        lamp.on()
        wait(0.3)
        lamp.off()
        wait(0.3)


blink(level.green_lamp, 2)
blink(level.yellow_lamp, 3)
blink(level.red_lamp, 5)
