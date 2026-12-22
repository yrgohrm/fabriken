from fabriken import start_level, wait

level = start_level("5-4")


def scale(ma, low, high):
    andel = (ma - 4) / 16
    return low + andel * (high - low)


print("12 mA på 0-10 bar =", scale(12, 0, 10), "bar")

level.level_display.show(scale(level.level_ma.value, 0, 2000))
level.pressure_display.show(scale(level.pressure_ma.value, 0, 10))
level.temp_display.show(scale(level.temp_ma.value, -50, 150))
