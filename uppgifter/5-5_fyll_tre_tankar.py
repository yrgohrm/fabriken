# Nivå 5-5: Fyll tre tankar  –  FUNKTION SOM STYR
#
# Fyll tankarna:  tank_1 till 300 liter
#                 tank_2 till 500 liter
#                 tank_3 till 800 liter
# En tank som redan har tillräckligt ska inte fyllas på.
#
# Skriv klart funktionen fill() och anropa den en gång per tank.
#
# Kommandon du behöver (inuti funktionen):
#   tank.level       pump.start()       pump.stop()
#   wait(0.05)
#
# Tips: du har redan löst det för EN tank i nivå 4-3.

from fabriken import start_level, wait

level = start_level("5-5")


def fill(pump, tank, target):
    # Fyll tank med pump tills nivån är target liter
    pass  # ta bort den här raden och skriv din kod här


# Anropa fill() för de tre tankarna här under:
