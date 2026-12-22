# Nivå 3-6: Fyll vid behov
#
# Om tanken innehåller mindre än 400 liter ska den fyllas till 800 liter.
# Annars ska ok_lamp tändas (och pumpen ska inte startas).
#
# Kommandon du behöver:
#   level.tank.level
#   level.pump.flow        pumpens flöde i liter per MINUT
#   level.pump.start()
#   level.pump.stop()
#   level.ok_lamp.on()
#   wait(sekunder)
#
# Tips: du har redan löst påfyllningen i nivå 2-5!

from fabriken import start_level, wait

level = start_level("3-6")

# Skriv din kod här under:

