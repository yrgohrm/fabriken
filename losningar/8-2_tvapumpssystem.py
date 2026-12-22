from fabriken import start_level, wait

level = start_level("8-2")

# Plats 0 = pump 1, plats 1 = pump 2
pumps = [level.pump_1, level.pump_2]
lamps = [level.fault_lamp_1, level.fault_lamp_2]
faulty = [False, False]
last_ok = [0, 0]  # senaste tidpunkten då pumpen gjorde som den skulle


def check_pump(i):
    """Larma om pump i är startad men inte har haft något flöde på 2 sekunder."""
    if pumps[i].is_running and not pumps[i].has_flow:
        if level.time - last_ok[i] > 2:
            faulty[i] = True
            lamps[i].on()
    else:
        last_ok[i] = level.time


def control(i, run):
    """Startar eller stoppar pump i. En trasig pump får aldrig gå."""
    if run and not faulty[i]:
        pumps[i].start()
    else:
        pumps[i].stop()


filling = False  # fylls tanken just nu?
assist = False  # behövs hjälppumpen?
lead = 0  # pumpen som ska starta först

while True:
    check_pump(0)
    check_pump(1)

    liters = level.tank.level
    if liters < 400:
        filling = True
    if liters < 250:
        assist = True
    if liters > 700 and filling:
        filling = False
        assist = False
        lead = 1 - lead  # den andra pumpen börjar nästa gång

    other = 1 - lead
    control(lead, filling)
    control(other, filling and (assist or faulty[lead]))

    wait(0.05)
