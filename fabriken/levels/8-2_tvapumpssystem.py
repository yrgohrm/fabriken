"""Nivå 8-2 (projekt): Tvåpumpssystem. Hysteres, växling, hjälppump och pumpfel."""
from fabriken.components import Cabinet, Lamp, Pump, Tank, Valve
from fabriken.level import Level
from fabriken.sequence import TestSequence

START, STOP, ASSIST = 400, 700, 250

level = Level(
    id="8-2",
    title="Tvåpumpssystem",
    mode="plc",
    time_limit=70,
    description=(
        f"Projekt. Under {START} l: starta EN pump. Över {STOP} l: stoppa alla pumpar. Under {ASSIST} l: "
        "starta den andra pumpen också. Pumparna ska turas om att vara den som startar först.\n"
        "Får en pump startsignal men pump_N_running blir inte True på 2 s: tänd fault_lamp_N, stoppa den "
        "och använd den andra pumpen."
    ),
)

tank = level.add(Tank("tank", 5, 3, capacity=1000, level=450, size=5))
p1 = level.add(Pump("pump_1", 1, 3, tank, flow=2400))
p2 = level.add(Pump("pump_2", 1, 7, tank, flow=2400))
outlet = level.add(Valve("outlet", 9, 9, tank, flow=900))
outlet.listed = False
outlet._open = True
level.io_input("tank_level", lambda: round(tank._level, 1), number=True)
level.io_input("pump_1_running", lambda: p1._turning())
level.io_input("pump_2_running", lambda: p2._turning())
level.add(Cabinet(1, 11, 6, 3, label="Pumpfel"))
f1 = level.add(Lamp("fault_lamp_1", 2, 12, color="red", label="Pump 1"))
f2 = level.add(Lamp("fault_lamp_2", 5, 12, color="red", label="Pump 2"))
seq = level.add(TestSequence())
state = {"running": False}

level.fail_if("Tanken svämmade över!", lambda: tank.has_overflowed)


def turning():
    return [p for p in (p1, p2) if p._turning()]


def no_pump_above_stop():
    if tank._level > STOP + 10 and (p1._running or p2._running):
        return f"En pump går fast nivån är över {STOP} liter."
    return True


def no_early_start():
    running = bool(p1._running or p2._running)
    was = state["running"]
    state["running"] = running
    if running and not was and tank._level > START + 10:
        return f"En pump startade vid {tank._level:.0f} liter – vänta tills nivån är under {START} liter."
    return True


def some_pump_below_start():
    if tank._level < START - 10 and not turning():
        return f"Ingen pump går fast nivån är under {START} liter."
    return True


def both_below_assist():
    healthy = [p for p in (p1, p2) if not p._broken]
    if tank._level < ASSIST - 10 and len(turning()) < len(healthy):
        return f"Under {ASSIST} liter ska båda pumparna gå."
    return True


def setup_common(liters, outflow, grace):
    tank._set_level(liters)
    outlet._flow = outflow
    state["running"] = False
    seq.always(f"Ingen pump går över {STOP} liter", no_pump_above_stop, grace=0.15)
    seq.always(f"Pumparna startar först under {START} liter", no_early_start)
    seq.always(f"Minst en pump går under {START} liter", some_pump_below_start, grace=grace)
    seq.always(f"Båda pumparna går under {ASSIST} liter", both_below_assist, grace=grace)
    seq.always("Tanken blir aldrig nästan tom", lambda: tank._level > 120)


def normal():
    setup_common(450, 900, 0.3)
    seq.always("Ingen fellampa lyser", lambda: not f1._on and not f2._on)
    seq.check(50.0, "Pumparna har turats om att starta",
              lambda: p1._starts >= 1 and p2._starts >= 1 and abs(p1._starts - p2._starts) <= 1)


def heavy():
    setup_common(450, 3000, 0.3)
    seq.always("Ingen fellampa lyser", lambda: not f1._on and not f2._on)
    seq.end_at(50.0)


def broken(pump, lamp, other_lamp):
    def setup():
        pump._broken = True
        setup_common(450, 900, 2.6)
        seq.do(0.0, f"{pump.name} är trasig", lambda: None)
        seq.check_within(0.0, 50.0, f"{lamp.name} tänds", lambda: lamp._on)
        seq.always(f"{other_lamp.name} lyser inte", lambda: not other_lamp._on)
        seq.check(50.0, f"{pump.name} har fått stoppsignal", lambda: not pump._running)
    return setup


level.scenario("Normalt uttag", normal)
level.scenario("Stort uttag", heavy, stars=2)
level.scenario("Pump 1 trasig", broken(p1, f1, f2), stars=2)
level.scenario("Pump 2 trasig", broken(p2, f2, f1), stars=2)

level.hint("Börja med en pump och hysteres (5-4). Lägg sedan till den andra pumpen under 250 liter.")
level.hint("Växling: spara vilken pump som är 'först' i mem.lead (1 eller 2) och byt den varje gång pumparna stoppas.")
level.hint("Pumpfel: gör en funktion som övervakar en pump (som i 7-1) och anropa den för båda pumparna.")
