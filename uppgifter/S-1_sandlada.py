# Sandlådan – fri lek
#
# Här finns alla komponenter. Prova olika kommandon och se vad som händer!
# Listan till höger i fönstret visar vad komponenterna heter.

from fabriken import start_level, wait

level = start_level("S-1")

level.green_lamp.on()
level.conveyor.start()
level.sensor.wait_for_box()
level.conveyor.stop()
print("En låda kom fram till givaren!")
