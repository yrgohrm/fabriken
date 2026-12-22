# Nivå 2-8: Blanda efter recept
#
# Blanda saft i tanken. order_display visar hur många liter kunden vill ha.
# Receptet är 80 % vatten och 20 % koncentrat. Tanken är tom från början.
#
# Kommandon du behöver:
#   level.order_display.value    beställningen i liter
#   level.water_pump.flow        flöde i liter per MINUT
#   level.juice_pump.flow        (pumparna har olika flöde!)
#   level.water_pump.start()     level.water_pump.stop()
#   level.juice_pump.start()     level.juice_pump.stop()
#   wait(sekunder)
#
# Tips: räkna först på papper. Beställningen är 500 liter – hur mycket vatten
#       och hur mycket koncentrat blir det?

from fabriken import start_level, wait

level = start_level("2-8")

# Skriv din kod här under:
