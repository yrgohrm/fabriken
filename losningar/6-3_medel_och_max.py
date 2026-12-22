from fabriken import start_level, wait

level = start_level("6-3")

levels = [level.tank_1.level, level.tank_2.level, level.tank_3.level, level.tank_4.level]

level.average_display.show(sum(levels) / len(levels))
level.max_display.show(max(levels))
level.diff_display.show(max(levels) - min(levels))
