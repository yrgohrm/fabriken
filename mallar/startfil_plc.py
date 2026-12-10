# MALL: startfil för eleverna (lägg den i uppgifter/ med samma namn som nivån,
# t.ex. uppgifter/X-2_min_plcniva.py, och nivåfilen i uppgifter/nivaer/).
#
# Beskriv uppgiften, signalerna och gärna ett tips här i kommentarerna.

from fabriken import run_plc


def scan(io, mem):
    pass  # ersätt med din kod


run_plc("X-2", scan)
