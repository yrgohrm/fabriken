# Nivå P-3: Fördröjd start  –  SCANLÄGE
#
# När start_button trycks ska warning_lamp lysa i 3 sekunder (så att ingen står
# vid bandet). Sedan startar bandet och lampan släcks.
# stop_button stoppar allt – även under varningen.
#
# Kommandon du behöver:
#   io.start_button, io.stop_button    (ingångar)
#   io.warning_lamp = ..., io.conveyor = ...   (utgångar)
#   io.time                            sekunder sedan start (t.ex. 12.35)
#   mem.namn                           ditt eget minne – finns kvar till nästa scan (börjar som False)
#
# Extra: lampan blinkar under varningen.
#
# Tips: en timer i en PLC är inget annat än "spara tiden när något börjar,
# och jämför med tiden nu".  Rita ett flödesschema först!

from fabriken import run_plc


def scan(io, mem):
    pass  # pass betyder "gör ingenting" – ersätt med din kod


run_plc("P-3", scan)
