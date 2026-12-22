from fabriken import start_level, wait

level = start_level("3-6")

farg = level.camera.color

if farg == "red":
    level.red_lamp.on()
elif farg == "blue":
    level.blue_lamp.on()
else:
    level.unknown_lamp.on()
