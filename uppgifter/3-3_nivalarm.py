# Nivå 3-3: Nivålarm
#
# Tänd rätt lampa för tankens nivå:
#   under 200 liter  ->  low_lamp
#   över 800 liter   ->  high_lamp
#   annars           ->  ok_lamp
# Bara en lampa får lysa.
#
# Kommandon du behöver:
#   level.tank.level
#   level.low_lamp.on()   level.ok_lamp.on()   level.high_lamp.on()
#
# Så här ser en if-sats med flera val ut:
#
#   if villkor1:
#       ...
#   elif villkor2:
#       ...
#   else:
#       ...

from fabriken import start_level, wait

level = start_level("3-3")

# Skriv din kod här under:

