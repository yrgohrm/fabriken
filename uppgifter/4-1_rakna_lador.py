# Nivå 4-1: Räkna lådor
#
# Starta bandet och stoppa det när exakt 5 lådor har passerat givaren.
# Extra: visa antalet lådor på counter_display medan de räknas.
#
# Kommandon du behöver:
#   level.conveyor.start()
#   level.conveyor.stop()
#   level.sensor.wait_for_box()      väntar tills nästa låda kommer fram till givaren
#   level.counter_display.show(x)
#
# Så här ser en for-loop ut. Raderna med indrag körs 3 gånger:
#
#   for i in range(3):
#       print("Varv", i)

from fabriken import start_level, wait

level = start_level("4-1")

# Skriv din kod här under:

