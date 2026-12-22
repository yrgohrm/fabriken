# Nivå 0-7: Öppna porten
#
# En truck ska köra igenom porten:
#   1. Öppna porten helt och stoppa motorn.
#   2. Håll porten öppen i 3 sekunder.
#   3. Stäng porten helt och stoppa motorn.
# Det tar 4 sekunder att öppna och 4 sekunder att stänga.
#
# Kommandon du behöver:
#   level.door.move_up()      kör porten uppåt
#   level.door.move_down()    kör porten nedåt
#   level.door.stop()         stoppar motorn
#   wait(sekunder)

from fabriken import start_level, wait

level = start_level("0-7")

# Skriv din kod här under:
