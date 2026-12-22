from fabriken import run_plc


def scan(io, mem):
    # Självhållning – exakt samma logik som en start/stopp-krets i ladder
    mem.motor = (io.start_button or mem.motor) and not io.stop_button
    io.conveyor = mem.motor
    io.lamp_running = mem.motor


run_plc("P-1", scan)
