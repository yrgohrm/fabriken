from fabriken import start_level, wait

level = start_level("6-6")

tanks = [level.tank_1, level.tank_2, level.tank_3, level.tank_4]
lamps = [level.lamp_1, level.lamp_2, level.lamp_3, level.lamp_4]

for i in range(4):  # fel 1: kolon saknades, fel 2: range(1, 5) – index börjar på 0
    if tanks[i].level < 200:  # fel 3: här stod >
        lamps[i].on()
