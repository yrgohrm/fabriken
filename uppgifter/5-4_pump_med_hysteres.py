# Nivå 5-4: Pump med hysteres  –  SCANLÄGE
#
# Vatten tappas hela tiden ur tanken. Håll nivån mellan 300 och 700 liter:
#   - under 300 liter: starta pumpen
#   - över 700 liter:  stoppa pumpen
#   - däremellan:      pumpen fortsätter som den gör
#
#   io.tank_level        nivån i liter (analog ingång, IW64)
#   io.pump = ...        (utgång)
#   io.alarm_lamp = ...  (utgång)
#
# Extra: alarm_lamp lyser när nivån är under 200 liter.
#
# Fundera: varför inte bara "pumpen går när nivån är under 500"?
#          Prova gärna – och titta på pumpen!

from fabriken import run_plc


def scan(io, mem):
    pass  # ersätt med din kod


run_plc("5-4", scan)
