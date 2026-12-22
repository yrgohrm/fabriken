# Nivå 2-4: Skala givarsignalen
#
# Nivågivaren ger 4 mA när tanken är tom och 20 mA när den är full.
# Räkna om signalen till procent och visa det på percent_display.
#
# Extra: tanken rymmer 2000 liter – visa även volymen på liters_display.
#
# Kommandon du behöver:
#   level.level_sensor.ma          givarens signal i mA
#   level.percent_display.show(x)
#   level.liters_display.show(x)
#
# Tips: rita först upp en linje där 4 mA = 0 % och 20 mA = 100 %.
#       Hur många mA är det mellan tom och full tank?

from fabriken import start_level, wait

level = start_level("2-4")

# Skriv din kod här under:

