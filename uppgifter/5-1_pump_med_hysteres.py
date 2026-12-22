# Nivå 5-1: Pump med hysteres  –  EGEN FUNKTION
#
# Vatten tappas hela tiden ur tanken. Håll nivån mellan 300 och 700 liter:
#   - under 300 liter: starta pumpen
#   - över 700 liter:  stoppa pumpen
#   - däremellan:      pumpen fortsätter som den gör
#
# Skriv klart funktionen pump_should_run() så att den returnerar True eller False.
# Använd den sedan i loopen för att starta och stoppa pumpen.
#
# Kommandon du behöver:
#   level.tank.level           nivån i liter
#   level.pump.is_running      True om pumpen är startad
#   level.pump.start()         level.pump.stop()
#   level.alarm_lamp.on()      level.alarm_lamp.off()
#
# Extra: alarm_lamp lyser när nivån är under 200 liter.
#
# Fundera: varför inte bara "pumpen går när nivån är under 500"?
#          Prova gärna – och titta på pumpen!

from fabriken import start_level, wait

level = start_level("5-1")


def pump_should_run(liters, running):
    # liters = nivån i tanken, running = går pumpen just nu?
    return running  # ändra så att funktionen följer reglerna ovan


while True:
    # Anropa pump_should_run() här, och starta eller stoppa pumpen

    wait(0.05)  # låt fabriken gå en liten stund innan nästa varv
