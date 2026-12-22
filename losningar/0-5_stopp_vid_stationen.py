from fabriken import start_level, wait

level = start_level("0-5")

# Till stationen
level.conveyor.start()
wait(4)
level.conveyor.stop()

# Etiketten sätts på
wait(2)

# Vidare till målet
level.conveyor.start()
wait(5)
level.conveyor.stop()
