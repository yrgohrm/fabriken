from fabriken import run_plc


def scan(io, mem):
    if io.tank_level < 300:
        io.pump = True
    if io.tank_level > 700:
        io.pump = False
    # Mellan 300 och 700 skrivs inget – utgången behåller sitt värde

    io.alarm_lamp = io.tank_level < 200


run_plc("5-4", scan)
