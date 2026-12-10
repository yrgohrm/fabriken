from fabriken import start_level, wait

level = start_level("2-2")

ma = level.level_sensor.ma
procent = (ma - 4) / 16 * 100
liter = procent / 100 * 2000

print("Signal:", ma, "mA =", procent, "%")
level.percent_display.show(procent)
level.liters_display.show(liter)
