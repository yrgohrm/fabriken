# Nivå 5-1: Blinka med en funktion  –  DIN FÖRSTA FUNKTION
#
# Tre lampor ska blinka i tur och ordning:
#   green_lamp 2 gånger, yellow_lamp 3 gånger, red_lamp 5 gånger.
#
# Skriv klart funktionen blink() och anropa den tre gånger.
#
# Kommandon du behöver:
#   lamp.on()      lamp.off()      (lamp är funktionens parameter)
#   wait(0.3)
#
# Fundera: hur många rader hade det blivit utan funktion och utan loop?

from fabriken import start_level, wait

level = start_level("5-1")


def blink(lamp, times):
    # lamp = lampan som ska blinka, times = hur många gånger
    pass  # ta bort den här raden och skriv din kod här


# Anropa blink() en gång för varje lampa här under:
