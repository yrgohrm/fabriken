# Nivå 7-1: Pumpfel och kabelbrott  –  ROBUST AUTOMATION
#
# Koden nedan håller nivån mellan 300 och 700 liter – så länge allt fungerar.
# Men i verkligheten går saker sönder! Bygg ut den så att alarm_lamp tänds
# och pumpen stängs av om:
#   - pumpen har fått startsignal men io.pump_running inte blivit True på 2 s
#   - level_sensor visar under 3,5 mA (kabelbrott – en 4–20 mA-givare
#     ger aldrig under 4 mA när den är hel)
# Larmet ska ligga kvar tills någon kvitterar.
#
# Ingångar:  io.level_sensor (mA), io.pump_running (återkoppling från pumpen),
#            io.reset_button
# Utgångar:  io.pump, io.alarm_lamp
#
# Extra: reset_button kvitterar (släcker) larmet när felet är borta.

from fabriken import run_plc


def ma_to_liters(ma):
    return (ma - 4) / 16 * 1000


def scan(io, mem):
    liters = ma_to_liters(io.level_sensor)
    if liters < 300:
        io.pump = True
    if liters > 700:
        io.pump = False


run_plc("7-1", scan)
