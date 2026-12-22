from fabriken import start_level, wait

level = start_level("1-7")

# Öppna
level.door.move_up()
wait(4)
level.door.stop()

# Trucken kör igenom
wait(3)

# Stäng
level.door.move_down()
wait(4)
level.door.stop()
