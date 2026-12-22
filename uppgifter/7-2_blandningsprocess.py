# Nivå 7-2: Blandningsprocess  –  SEKVENS
#
# Ett tryck på start_button kör en sats:
#   1. fyll med pump_a till 300 liter
#   2. fyll med pump_b till 600 liter
#   3. rör om med mixer i 5 sekunder
#   4. töm med drain tills tanken är tom
#   5. tänd done_lamp och vänta på nästa start
# Tryck på start_button under en pågående sats ska inte störa.
#
# Kommandon du behöver:
#   level.start_button.is_pressed    level.stop_button.is_pressed
#   level.tank.level                 nivån i liter
#   level.pump_a.start()  .stop()    (samma för pump_b och mixer)
#   level.drain.open()    .close()
#   level.done_lamp.on()  .off()
#   level.time                       sekunder sedan nivån startade
#
# Extra: stop_button avbryter satsen när som helst. Då ska pumpar och omrörare
#        stanna och tanken tömmas. Sedan ska det gå att starta en ny sats.
#
# Tips: skriv först en lista över stegen och vad som gör att man går vidare.
# Sedan blir koden nästan en avskrift.

from fabriken import start_level, wait

level = start_level("7-2")

step = 0  # 0 = vänta på start

while True:
    if step == 0:
        pass  # ersätt med din kod

    wait(0.05)
