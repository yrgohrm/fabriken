# Nivå 6-2: Färglistan
#
# 8 lådor åker förbi kameran: röda, blå och bruna.
#   1. Spara varje lådas färg i en lista.
#   2. Stoppa bandet när alla 8 har passerat kameran.
#   3. Visa antalet röda på red_display och antalet blå på blue_display.
#
# Extra: visa på same_display hur många gånger två lådor i rad hade
#        samma färg. (red, red, blue, blue, blue ger 3)
#
# Kommandon du behöver:
#   level.conveyor.start()         level.conveyor.stop()
#   level.camera.wait_for_box()    väntar på nästa låda
#   level.camera.color             "red", "blue" eller "brown"
#   level.red_display.show(x)      level.blue_display.show(x)
#   level.same_display.show(x)
#
# Tips: skriv ut listan med print() så ser du om den stämmer med lådorna.

from fabriken import start_level, wait

level = start_level("6-2")

# Skriv din kod här under:
