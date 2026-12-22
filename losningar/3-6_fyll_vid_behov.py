from fabriken import start_level, wait

level = start_level("3-6")

if level.tank.level < 400:
    fattas = 800 - level.tank.level
    tid = fattas / (level.pump.flow / 60)
    level.pump.start()
    wait(tid)
    level.pump.stop()
else:
    level.ok_lamp.on()
