# Nivå 6-5: Tre tankar  –  FELSÖKNING
#
# Tre tankar ska regleras som i 5-6: pumpen startar under 300 liter och
# stoppar över 700 liter. I stället för att skriva samma kod tre gånger
# finns två funktioner som anropas för varje tank.
#
# MEN: koden nedan innehåller TRE FEL. Hitta och rätta dem!
#   - Kör programmet och läs vad snabbtestet säger.
#   - Titta i fönstret: vilken pump gör fel?
#   - Skriv ut värden med print() om du är osäker på vad som händer.
#   - Rätta ett fel i taget och kör igen.
#
# Kommandon du behöver (samma för tank_2, tank_3, pump_2 och pump_3):
#   level.tank_1.level               antal liter i tanken
#   level.pump_1.start()  .stop()
#   level.pump_1.is_running          True om pumpen går
#   level.average_display.show(x)    visar värdet x på displayen
#   print(x)                         skriver ut x här i Thonny
#
# Extra: average_display visar medelnivån i de tre tankarna.
#        Tips: lägg de tre nivåerna i en lista. Använd sum() och len().

from fabriken import start_level, wait

level = start_level("6-5")


def pump_should_run(liters, running):
    """Returnerar True om pumpen ska gå. running = går den just nu?"""
    if liters < 300:
        running = True
    if liters > 700:
        running == False
    return running


def control(pump, run):
    """Startar eller stoppar en pump."""
    if run:
        pump.start()
    else:
        pump.stop()


while True:
    control(level.pump_1, pump_should_run(level.tank_1.level, level.pump_1.is_running))
    control(level.pump_2, pump_should_run(level.tank_2.level, level.pump_1.is_running))
    control(level.pump_3, pump_should_run(level.tank_1.level, level.pump_3.is_running))

    wait(0.05)
