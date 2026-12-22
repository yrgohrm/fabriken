# Nivå 7-1: Trafikljus  –  SEKVENS
#
# Trafikljuset ska gå runt hela tiden:
#   grönt 5 s  ->  gult 2 s  ->  rött 5 s  ->  rött och gult 1 s  ->  grönt igen ...
#
# Kommandon du behöver:
#   level.car_red.on()     level.car_red.off()      (samma för car_yellow och car_green)
#   level.time             sekunder sedan nivån startade
#   level.night_switch.is_on                        (klicka på den i fönstret)
#
# Extra: när night_switch står på ska bara gult blinka.
#        När den slås av börjar ljuset om från grönt.
#
# Så här gör man en sekvens som kan reagera när som helst:
#   - en variabel step säger vilket steg du är i (0, 1, 2, 3)
#   - i varje steg: tänd rätt lampor, och byt steg när tiden har gått
#   - loopen går hela tiden, med en kort wait() i varje varv
#
# Rita ett tillståndsdiagram först!

from fabriken import start_level, wait

level = start_level("7-1")

step = 0
step_start = level.time  # när steget började

while True:
    if step == 0:
        level.car_green.on()
        # när ska vi gå till steg 1?
    elif step == 1:
        pass  # ersätt med din kod

    wait(0.05)
