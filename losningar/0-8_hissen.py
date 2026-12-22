from fabriken import start_level, wait

level = start_level("0-8")

# Upp två våningar
level.elevator.move_up()
wait(4)
level.elevator.stop()

# Lossning
level.unload_lamp.on()
wait(2)
level.unload_lamp.off()

# Ner en våning
level.elevator.move_down()
wait(2)
level.elevator.stop()
