# Nivå 3-5: Får bandet starta?
#
# Om nödstoppet är intryckt ELLER grinden är öppen:
#     tänd warning_lamp (bandet ska stå still)
# Annars:
#     starta bandet
#
# Kommandon du behöver:
#   level.emergency_stop.is_pressed
#   level.gate.is_closed
#   level.conveyor.start()
#   level.warning_lamp.on()
#
# Tips: rita en sanningstabell med de fyra möjliga fallen först.
#
# Fundera: "grinden är öppen" finns inte som kommando. Hur gör du om
#          "grinden är stängd" till sin motsats?

from fabriken import start_level, wait

level = start_level("3-5")

# Skriv din kod här under:
