# Nivå 7-2: Tre tankar med funktioner  –  FELSÖKNING
#
# Tre tankar ska regleras som i 5-4: pumpen startar under 300 liter och
# stoppar över 700 liter. I stället för att skriva samma kod tre gånger
# finns EN funktion, regulate(), som anropas för varje tank.
#
# MEN: koden nedan innehåller TRE FEL. Hitta och rätta dem!
#   - Kör programmet och läs vad snabbtestet säger.
#   - Titta i PLC:n i fönstret: vilken pump gör fel?
#   - Rätta ett fel i taget och kör igen.
#
# Ingångar:  io.level_1, io.level_2, io.level_3 (liter)
# Utgångar:  io.pump_1, io.pump_2, io.pump_3, io.average_display
#
# Extra: average_display visar medelnivån i de tre tankarna.
#        Tips: levels = [io.level_1, io.level_2, io.level_3]  och  sum(levels)

from fabriken import run_plc


def regulate(level, pump_on):
    """Hysteres: returnerar True om pumpen ska gå."""
    if level < 300:
        pump_on = True
    if level > 700:
        pump_on == False
    return pump_on


def scan(io, mem):
    io.pump_1 = regulate(io.level_1, io.pump_1)
    io.pump_2 = regulate(io.level_2, io.pump_1)
    io.pump_3 = regulate(io.level_1, io.pump_3)


run_plc("7-2", scan)
