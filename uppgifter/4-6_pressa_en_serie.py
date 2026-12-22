# Nivå 4-6: Pressa en serie
#
# order_display visar hur många detaljer som ska pressas.
# Kör pressen så många gånger. Den måste bli klar innan nästa
# pressning kan starta!
#
# Extra: visa på counter_display hur många detaljer som är klara.
#
# Kommandon du behöver:
#   level.order_display.value      antal detaljer som ska göras
#   level.press.start()            gör en pressning
#   level.press.is_running         True medan pressen arbetar
#   level.counter_display.show(x)
#   wait(0.05)
#
# Tips: i range() kan du skriva en variabel i stället för ett tal.

from fabriken import start_level, wait

level = start_level("4-6")

# Skriv din kod här under:
