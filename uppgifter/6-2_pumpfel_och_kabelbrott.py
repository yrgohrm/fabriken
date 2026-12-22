# Nivå 6-2: Pumpfel och kabelbrott  –  NÄR SAKER GÅR SÖNDER
#
# Koden nedan håller nivån mellan 300 och 700 liter – så länge allt fungerar.
# Men i verkligheten går saker sönder! Bygg ut den så att alarm_lamp tänds
# och pumpen stängs av om:
#   - pumpen är startad men har inte gett något vatten på 2 sekunder
#   - level_sensor visar under 3,5 mA (kabelbrott – en 4–20 mA-givare
#     ger aldrig under 4 mA när den är hel)
# Larmet ska ligga kvar tills någon kvitterar.
#
# Kommandon du behöver:
#   level.level_sensor.ma            givarens signal i mA
#   level.pump.is_running            True om programmet har startat pumpen
#   level.pump.has_flow              True om det verkligen kommer vatten
#   level.alarm_lamp.on()            level.alarm_lamp.off()
#   level.reset_button.is_pressed
#   level.time                       sekunder sedan nivån startade
#
# Extra: reset_button kvitterar (släcker) larmet när felet är borta.

from fabriken import start_level, wait

level = start_level("6-2")


def ma_to_liters(ma):
    return (ma - 4) / 16 * 1000


while True:
    liters = ma_to_liters(level.level_sensor.ma)
    if liters < 300:
        level.pump.start()
    if liters > 700:
        level.pump.stop()

    wait(0.05)
