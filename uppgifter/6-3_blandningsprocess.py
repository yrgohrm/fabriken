# Nivå 6-3: Blandningsprocess  –  SCANLÄGE, SEKVENS
#
# Ett tryck på start_button kör en sats:
#   1. fyll med pump_a till 300 liter
#   2. fyll med pump_b till 600 liter
#   3. rör om med mixer i 5 sekunder
#   4. töm med drain tills tanken är tom
#   5. tänd done_lamp och vänta på nästa start
# Tryck på start_button under en pågående sats ska inte störa.
#
# Ingångar:  io.start_button, io.tank_level (liter)
# Utgångar:  io.pump_a, io.pump_b, io.mixer, io.drain, io.done_lamp
#
# Tips: skriv först en lista över stegen och vad som gör att man går vidare
# (ett GRAFCET-liknande schema). Sedan blir koden nästan en avskrift.

from fabriken import run_plc


def scan(io, mem):
    pass  # ersätt med din kod


run_plc("6-3", scan)
