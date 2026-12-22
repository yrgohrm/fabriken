# Nivå 5-4: Skala alla givare  –  EN FUNKTION FÖR ALLA
#
# Tre givare ger 4-20 mA men har olika mätområden:
#   level_ma       0 till 2000 liter     ->  level_display
#   pressure_ma    0 till 10 bar         ->  pressure_display
#   temp_ma        -50 till 150 grader   ->  temp_display
#
# Skriv klart funktionen scale() så att den fungerar för alla tre.
#
# Kommandon du behöver:
#   level.level_ma.value          signalen i mA (samma för de andra)
#   level.level_display.show(x)   visar värdet x (samma för de andra)
#
# Testa funktionen för sig först! Vad ska scale(12, 0, 10) bli?

from fabriken import start_level, wait

level = start_level("5-4")


def scale(ma, low, high):
    # ma = signalen, low = värdet vid 4 mA, high = värdet vid 20 mA
    return 0  # ändra så att funktionen returnerar rätt svar


print("12 mA på 0-10 bar =", scale(12, 0, 10), "bar")

# Använd funktionen för de tre givarna här under:
