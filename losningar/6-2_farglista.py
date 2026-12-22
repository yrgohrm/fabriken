from fabriken import start_level, wait

level = start_level("6-2")

colors = []

level.conveyor.start()
for i in range(8):
    level.camera.wait_for_box()
    colors.append(level.camera.color)
level.conveyor.stop()

print(colors)
level.red_display.show(colors.count("red"))
level.blue_display.show(colors.count("blue"))

same = 0
for i in range(1, len(colors)):
    if colors[i] == colors[i - 1]:
        same = same + 1
level.same_display.show(same)
