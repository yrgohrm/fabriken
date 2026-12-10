# PLC-sandlådan  –  SCANLÄGE
#
# Fri lek! Alla signaler syns i PLC:n i fönstret.
#
# Ingångar:  io.start_button, io.stop_button, io.blue_button, io.sensor,
#            io.tank_sensor (4–20 mA)
# Utgångar:  io.green_lamp, io.red_lamp, io.yellow_lamp, io.conveyor,
#            io.pump, io.valve, io.display (visar ett tal)

from fabriken import run_plc


def scan(io, mem):
    io.green_lamp = io.start_button


run_plc("S-2", scan)
