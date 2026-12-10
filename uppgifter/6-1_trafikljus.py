# Nivå 6-1: Trafikljus  –  SCANLÄGE, SEKVENS
#
# Trafikljuset ska gå runt hela tiden:
#   grönt 5 s  ->  gult 2 s  ->  rött 5 s  ->  rött och gult 1 s  ->  grönt igen ...
#
#   io.car_red, io.car_yellow, io.car_green = ...   (utgångar)
#   io.night_switch                                  (ingång, klicka på den i fönstret)
#   io.time                                          sekunder sedan start
#
# Extra: när night_switch står på ska bara gult blinka.
#        När den slås av börjar ljuset om från grönt.
#
# Så här brukar man göra en sekvens i en PLC:
#   - en variabel mem.step säger vilket steg du är i (0, 1, 2, 3)
#   - i varje steg: sätt utgångarna, och byt steg när villkoret är uppfyllt
#
#   if mem.step == 0:
#       ...
#   elif mem.step == 1:
#       ...
#
# Rita ett tillståndsdiagram först!

from fabriken import run_plc


def scan(io, mem):
    if mem.step == 0:
        io.car_green = True
        # när ska vi gå till steg 1?


run_plc("6-1", scan)
