# Nivå 0-4: Startsekvens
#
# Maskinen startar i tre steg. Tänd lamporna i rätt ordning:
#   1. power_lamp   2. heat_lamp   3. ready_lamp
# Vänta 1 sekund mellan varje lampa. Alla tre ska lysa när du är klar.
#
# Kommandon du behöver:
#   level.power_lamp.on()
#   level.heat_lamp.on()
#   level.ready_lamp.on()
#   wait(1)
#
# Fundera: vad händer om du glömmer wait(1)? Prova!

from fabriken import start_level, wait

level = start_level("0-4")

# Skriv din kod här under:
