from fabriken import start_level, wait

level = start_level("2-5")

liter_1 = level.tank_1.level
liter_2 = level.tank_2.level
totalt = liter_1 + liter_2

level.total_display.show(totalt)
level.average_display.show(totalt / 2)
level.free_display.show(2000 - totalt)
