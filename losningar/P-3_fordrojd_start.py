from fabriken import run_plc


def scan(io, mem):
    # Starta varningen (bara om inget redan pågår)
    if io.start_button and not mem.warning and not mem.running:
        mem.warning = True
        mem.t0 = io.time

    # Timer: efter 3 sekunders varning startar bandet
    if mem.warning and io.time - mem.t0 >= 3:
        mem.warning = False
        mem.running = True

    if io.stop_button:
        mem.warning = False
        mem.running = False

    # Blinka: tänd första halvsekunden av varje sekund
    io.warning_lamp = mem.warning and (io.time - mem.t0) % 1 < 0.5
    io.conveyor = mem.running


run_plc("P-3", scan)
