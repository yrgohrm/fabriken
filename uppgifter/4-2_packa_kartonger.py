# Nivå 4-2: Packa kartonger
#
# Packa 3 kartonger med exakt 6 lådor i varje.
# När en kartong är full: stoppa bandet, byt kartong och starta bandet igen.
#
# Kommandon du behöver:
#   level.conveyor.start()
#   level.conveyor.stop()
#   level.carton.wait_for_box()    väntar tills nästa låda har landat i kartongen
#   level.carton.replace()         skickar iväg kartongen och ställer dit en ny
#
# Tips: rita ett flödesschema först! Du behöver en loop inuti en annan loop.

from fabriken import start_level, wait

level = start_level("4-2")

# Skriv din kod här under:

