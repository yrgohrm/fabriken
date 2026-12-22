# Nivå 4-5: Fyll tills det räcker
#
# Fyll tanken till 750 liter. Pumpens flöde är olika varje gång, så det går
# inte att räkna ut tiden i förväg med ett fast tal. Titta i stället på
# nivån medan pumpen går, och stoppa när det räcker.
#
# Är det redan tillräckligt mycket i tanken behövs ingen påfyllning.
#
# Kommandon du behöver:
#   level.tank.level       antal liter i tanken just nu
#   level.pump.start()
#   level.pump.stop()
#   wait(0.05)             väntar en mycket kort stund
#
# Så här ser en while-loop ut. Raderna med indrag upprepas så länge
# villkoret är sant:
#
#   while villkor:
#       ...

from fabriken import start_level, wait

level = start_level("4-5")

# Skriv din kod här under:
