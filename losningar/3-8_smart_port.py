from fabriken import start_level, wait

level = start_level("3-8")

if level.door.is_closed:
    level.door.move_up()
    wait(4)
    level.door.stop()
elif level.obstacle.is_blocked:
    level.blocked_lamp.on()
else:
    level.door.move_down()
    wait(4)
    level.door.stop()
