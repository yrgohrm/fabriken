# Nivå 1-8: Hissen upp och ner
#
# Hissen står på våning 1.
#   1. Kör till våning 3 och stoppa.
#   2. Stå still i 2 sekunder så att lasten hinner av.
#   3. Kör ner till våning 2 och stoppa.
# Det tar 2 sekunder att åka en våning.
#
# Extra: låt unload_lamp lysa bara medan hissen står still på våning 3.
#
# Kommandon du behöver:
#   level.elevator.move_up()
#   level.elevator.move_down()
#   level.elevator.stop()
#   level.unload_lamp.on()      level.unload_lamp.off()
#   wait(sekunder)

from fabriken import start_level, wait

level = start_level("1-8")

# Skriv din kod här under:
