# Nivå 5-3: Två pressar  –  FUNKTION SOM SVARAR JA ELLER NEJ
#
# Varje press har en egen knapp och en egen grind. En press får bara starta om
# dess knapp hålls in och dess grind är stängd. Annars ska dess larmlampa tändas.
#
# Skriv klart funktionen is_safe() och använd den för båda pressarna.
#
# Kommandon du behöver:
#   button.is_pressed      gate.is_closed       (inuti funktionen)
#   level.press_1.start()  level.press_2.start()
#   level.alarm_1.on()     level.alarm_2.on()
#   level.button_1, level.button_2, level.gate_1, level.gate_2

from fabriken import start_level, wait

level = start_level("5-3")


def is_safe(button, gate):
    # Returnera True om knappen hålls in OCH grinden är stängd, annars False
    return False  # ändra den här raden


# Använd is_safe() i en if-sats för varje press här under:
