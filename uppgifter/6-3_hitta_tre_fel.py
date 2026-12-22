# Nivå 6-3: Hitta tre fel  –  FELSÖKNING
#
# Lampan under en tank ska lysa om tanken innehåller mindre än 200 liter.
#
# MEN: koden nedan innehåller TRE FEL. Rätta ett i taget och kör igen.
#   1. Ett syntaxfel:  programmet startar inte alls.
#   2. Ett körfel:     programmet startar men kraschar.
#   3. Ett logikfel:   programmet kör klart men gör fel sak.
#
# Kommandon du behöver:
#   tanks[i].level           antal liter i tank nummer i i listan
#   lamps[i].on()            tänder lampa nummer i i listan
#   range(a, b)              ger talen från a till och med b - 1
#   print(x)                 skriver ut x här i Thonny
#
# Läs felmeddelandet noga varje gång – vilken rad pekar det på?
# Skriv gärna ut i och tanks[i].level med print() i loopen.

from fabriken import start_level, wait

level = start_level("6-3")

tanks = [level.tank_1, level.tank_2, level.tank_3, level.tank_4]
lamps = [level.lamp_1, level.lamp_2, level.lamp_3, level.lamp_4]

for i in range(1, 5)
    if tanks[i].level > 200:
        lamps[i].on()
