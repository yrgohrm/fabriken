"""Nivå 7-1: Pumpfel och kabelbrott. Begrepp: robust automation, larm, funktioner."""
from fabriken.components import Button, Cabinet, Lamp, LevelTransmitter, Pump, Tank, Valve
from fabriken.level import Level
from fabriken.sequence import TestSequence

LOW, HIGH = 300, 700

level = Level(
    id="7-1",
    title="Pumpfel och kabelbrott",
    mode="plc",
    description=(
        f"Håll nivån mellan {LOW} och {HIGH} liter som i 5-4, men nu mäter level_sensor i mA "
        "(4 mA = tom, 20 mA = 1000 l). Larma (alarm_lamp) och stäng av pumpen om:\n"
        "• pumpen har fått startsignal men pump_running inte blivit True på 2 s\n"
        "• level_sensor visar under 3,5 mA (kabelbrott)\n"
        "Extra: reset_button kvitterar larmet när felet är borta."
    ),
)

tank = level.add(Tank("tank", 4, 3, capacity=1000, level=450, size=5))
pump = level.add(Pump("pump", 1, 5, tank, flow=3000))
sensor = level.add(LevelTransmitter("level_sensor", tank))
outlet = level.add(Valve("outlet", 6, 10, tank, flow=1200))
outlet.listed = False
outlet._open = True
level.io_input("pump_running", lambda: pump._turning())
level.add(Cabinet(1, 11, 6, 3, label="Larm"))
alarm = level.add(Lamp("alarm_lamp", 2, 12, color="red", label="Larm"))
reset = level.add(Button("reset_button", 5, 12, color="black", label="Kvittera"))
seq = level.add(TestSequence())
model = {"on": False, "changed": 0.0}

level.fail_if("Tanken svämmade över!", lambda: tank.has_overflowed)


def follows_rules():
    lvl = tank._level
    want = True if lvl < LOW else False if lvl > HIGH else model["on"]
    if want != model["on"]:
        model["on"] = want
        model["changed"] = tank._now()
    if pump._running == model["on"] or tank._now() - model["changed"] < 0.15:
        return True
    if pump._running:
        return f"Pumpen går vid {lvl:.0f} liter – den ska stå still (start under {LOW}, stopp över {HIGH})."
    return f"Pumpen står still vid {lvl:.0f} liter – den ska gå (start under {LOW}, stopp över {HIGH})."


def setup(liters):
    tank._set_level(liters)
    model["on"] = False
    model["changed"] = 0.0


def normal():
    setup(450)
    seq.always(f"Nivån hålls mellan {LOW} och {HIGH} liter", follows_rules)
    seq.always("Inget larm när allt fungerar", lambda: not alarm._on)
    seq.end_at(40)


def broken_pump():
    setup(250)
    pump._broken = True
    seq.do(0.0, "Pumpen är trasig", lambda: None)
    seq.check_during(0.3, 1.8, "Inget larm de första 2 sekunderna", lambda: not alarm._on)
    seq.check_within(1.8, 2.6, "alarm_lamp tänds när pumpen inte går", lambda: alarm._on)
    seq.check(2.8, "Startsignalen till pumpen är avslagen", lambda: not pump._running)
    seq.check_during(2.8, 8.0, "Larmet ligger kvar och pumpen startas inte igen",
                     lambda: alarm._on and not pump._running)


def cable_break(at, liters):
    def scenario():
        setup(liters)
        seq.do(at, "Kabeln till level_sensor går av (0 mA)", lambda: setattr_fault(0.0))
        seq.check_during(0.3, at - 0.1, "Inget larm innan felet", lambda: not alarm._on)
        seq.check_within(at, at + 0.4, "alarm_lamp tänds vid kabelbrott", lambda: alarm._on)
        seq.check_during(at + 0.5, at + 5, "Pumpen står still och larmet ligger kvar",
                         lambda: alarm._on and not pump._running)
        seq.do(at + 6, "Kabeln lagas", lambda: setattr_fault(None))
        seq.press(reset, at=at + 7)
        seq.check(at + 7.6, "Larmet släcks när man kvitterar", lambda: not alarm._on, optional=True)
    return scenario


def setattr_fault(value):
    sensor._fault_ma = value


def pump_breaks_later():
    setup(450)
    pump._broken = True
    seq.check_during(0.3, 9.3, "Inget larm innan pumpen behövs", lambda: not alarm._on)
    seq.check_within(9.3, 10.4, "alarm_lamp tänds när pumpen inte startar", lambda: alarm._on)
    seq.check(10.6, "Startsignalen till pumpen är avslagen", lambda: not pump._running)


level.scenario("Allt fungerar", normal)
level.scenario("Trasig pump", broken_pump)
level.scenario("Kabelbrott", cable_break(10.0, 450))
level.scenario("Kabelbrott medan pumpen går", cable_break(3.0, 250), stars=2)
level.scenario("Pumpen startar inte när den behövs", pump_breaks_later, stars=2)

level.hint("Skriv en funktion som räknar om mA till liter: def ma_to_liters(ma): return (ma - 4) / 16 * 1000")
level.hint("Larmet ska ligga kvar: spara det i mem.alarm. När mem.alarm är True ska io.pump vara False.")
level.hint("Pumpfel: när io.pump är True men io.pump_running är False – spara tiden när det började, "
           "och larma när det pågått mer än 2 sekunder.")
