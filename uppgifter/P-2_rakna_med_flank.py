# Nivå P-2: Räkna lådor med flank  –  SCANLÄGE
#
# Bandet ska gå hela tiden. counter_display ska visa hur många lådor
# som har passerat givaren.
#
# Kommandon du behöver:
#   io.sensor                True när en låda står framför givaren (ingång)
#   io.reset_button          (ingång)
#   io.conveyor = ...        (utgång)
#   io.counter_display = ... visar ett tal (analog utgång)
#   mem.namn                 ditt eget minne – finns kvar till nästa scan (börjar som False)
#
# Extra: reset_button nollställer räknaren.
#
# Koden nedan räknar FEL. Kör den och titta på PLC:n i fönstret.
# Pausa (mellanslag) och stega en scan i taget (S) när en låda passerar.
# Hur många scanningar ser givaren samma låda?

from fabriken import run_plc


def scan(io, mem):
    io.conveyor = True
    if io.sensor:
        mem.count = mem.count + 1
    io.counter_display = mem.count


run_plc("P-2", scan)
