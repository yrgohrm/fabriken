# Nivå P-1: Start och stopp  –  SCANLÄGE
#
# Nu tänker vi som en PLC! Du skriver en funktion scan(io, mem) som Fabriken
# kör om och om igen, 20 gånger per sekund. Varje gång:
#   1. ingångarna läses in i io      (knappar, givare)
#   2. din scan(io, mem) körs
#   3. utgångarna i io skrivs ut     (band, lampor)
#
# Kommandon du behöver:
#   io.start_button      True medan knappen hålls in (ingång, I0.0)
#   io.stop_button       True medan knappen hålls in (ingång, I0.1)
#   io.conveyor = ...    True = bandet går          (utgång, Q0.1)
#   io.lamp_running = ...                           (utgång, Q0.0)
#   mem.namn             ditt eget minne – finns kvar till nästa scan (börjar som False)
#
# Uppgift: ett tryck på start_button startar bandet och det ska FORTSÄTTA gå när
# knappen släpps. Ett tryck på stop_button stoppar det. lamp_running lyser när bandet går.
#
# Koden nedan är en början. Kör den och klicka på Start i fönstret.
# Vad händer när du släpper knappen? Det är det du ska lösa!
#
# Prova också: Mellanslag = paus, S = kör EN scan i taget.

from fabriken import run_plc


def scan(io, mem):
    io.conveyor = io.start_button


run_plc("P-1", scan)
