# Nivå 5-3: Tre ugnar  –  FUNKTION SOM RETURNERAR
#
# Tre ugnar mäter temperaturen i Celsius. Visa samma temperaturer i
# Fahrenheit. Skriv klart funktionen och använd den för alla tre ugnarna.
#
#   Fahrenheit = Celsius · 1,8 + 32
#
# Kommandon du behöver:
#   level.celsius_1.value         level.celsius_2.value  ...
#   level.fahrenheit_1.show(x)    level.fahrenheit_2.show(x)  ...
#
# Testa funktionen för sig först! print(to_fahrenheit(100)) ska bli 212.

from fabriken import start_level, wait

level = start_level("5-3")


def to_fahrenheit(celsius):
    return 0  # ändra så att funktionen returnerar rätt svar


print("100 °C =", to_fahrenheit(100), "°F")

# Använd funktionen för de tre ugnarna här under:
