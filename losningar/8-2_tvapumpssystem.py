from fabriken import run_plc


def supervise(cmd, running, n, mem):
    """Larma om pumpen n fått startsignal men inte går efter 2 s. Returnerar True om pumpen är trasig."""
    key = f"t{n}"
    if cmd and not running:
        if mem.timers.get(key) is None:
            mem.timers[key] = mem.now
        elif mem.now - mem.timers[key] > 2:
            mem.faulty[n] = True
    else:
        mem.timers[key] = None
    return mem.faulty[n]


def scan(io, mem):
    if not mem.started:
        mem.started = True
        mem.lead = 1
        mem.timers = {}
        mem.faulty = {1: False, 2: False}
    mem.now = io.time

    supervise(io.pump_1, io.pump_1_running, 1, mem)
    supervise(io.pump_2, io.pump_2_running, 2, mem)

    if io.tank_level < 400:
        mem.on = True
    if io.tank_level > 700:
        if mem.on:
            mem.lead = 2 if mem.lead == 1 else 1  # växla nästa gång
        mem.on = False

    lead, other = (1, 2) if mem.lead == 1 else (2, 1)
    if mem.faulty[lead] and not mem.faulty[other]:
        lead, other = other, lead
    want = {1: False, 2: False}
    if mem.on:
        want[lead] = True
        if io.tank_level < 250 or mem.assist:
            mem.assist = True
            want[other] = True
    else:
        mem.assist = False

    io.pump_1 = want[1] and not mem.faulty[1]
    io.pump_2 = want[2] and not mem.faulty[2]
    io.fault_lamp_1 = mem.faulty[1]
    io.fault_lamp_2 = mem.faulty[2]


run_plc("8-2", scan)
