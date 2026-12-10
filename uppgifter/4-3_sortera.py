# Nivå 4-3: Sortera lådor
#
# 8 lådor kommer. Blå lådor ska knuffas ner i blue_bin med kolven.
# Röda lådor ska åka vidare till red_bin i slutet av bandet.
#
# Extra: sortera utan att någonsin stoppa bandet.
#
# Kommandon du behöver:
#   level.conveyor.start()
#   level.conveyor.stop()
#   level.camera.wait_for_box()    väntar tills nästa låda kommer fram till kameran
#   level.camera.color             "red" eller "blue" (färgen på lådan framför kameran)
#   level.pusher.push()            knuffar ut kolven och väntar tills den är tillbaka

from fabriken import start_level, wait

level = start_level("4-3")

# Skriv din kod här under:

