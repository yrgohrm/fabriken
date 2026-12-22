"""Nivå 7-2: Blandningsprocess. Begrepp: sekvens i flera steg med villkor och timer."""
from fabriken.components import Button, Cabinet, Lamp, Mixer, Pump, Tank, Valve
from fabriken.level import Level
from fabriken.sequence import TestSequence

A, B, MIX = 300, 600, 5

level = Level(
    id="7-2",
    title="Blandningsprocess",
    time_limit=75,
    description=(
        f"Ett tryck på start_button kör en sats: fyll med pump_a till {A} liter → fyll med pump_b till "
        f"{B} liter → rör om med mixer i {MIX} s → töm med drain tills tanken är tom → tänd done_lamp. "
        "Ett nytt tryck startar nästa sats. Tryck under en pågående sats ska inte störa.\n\n"
        "Extra: stop_button avbryter satsen när som helst – pumpar och omrörare stannar och tanken töms."
    ),
)

tank = level.add(Tank("tank", 4, 3, capacity=1000, level=0, size=5))
pump_a = level.add(Pump("pump_a", 1, 3, tank, flow=3000))
pump_b = level.add(Pump("pump_b", 1, 7, tank, flow=3000))
mixer = level.add(Mixer("mixer", tank))
drain = level.add(Valve("drain", 9, 9, tank, flow=3600))
level.add(Cabinet(1, 11, 7, 3, label="Manöverpanel"))
start = level.add(Button("start_button", 2, 12, color="green", label="Start"))
done = level.add(Lamp("done_lamp", 4, 12, color="green", label="Klar"))
stop = level.add(Button("stop_button", 6, 12, color="red", label="Avbryt"))
seq = level.add(TestSequence())


def rules():
    lvl = tank._level
    if pump_a._running and pump_b._running:
        return "pump_a och pump_b får inte gå samtidigt."
    if pump_a._running and lvl > A + 15:
        return f"pump_a ska stanna när tanken har {A} liter."
    if pump_b._running and lvl < A - 10:
        return f"Fyll med pump_a till {A} liter innan pump_b startar."
    if pump_b._running and lvl > B + 15:
        return f"pump_b ska stanna när tanken har {B} liter."
    if mixer._running and lvl < B - 10:
        return f"Omröraren får bara gå när tanken är fylld ({B} liter)."
    if drain._open and mixer._run_time < MIX - 0.1:
        return f"Tanken började tömmas innan omröraren gått i {MIX} sekunder."
    if drain._open and (pump_a._running or pump_b._running):
        return "Pumparna ska stå still när tanken töms."
    return True


def finished():
    return tank._level < 5 and done._on and not drain._open


def amounts(batches):
    return lambda: (abs(pump_a._pumped - A * batches) <= 20 * batches
                    and abs(pump_b._pumped - (B - A) * batches) <= 20 * batches)


def one_batch():
    seq.always("Stegen kommer i rätt ordning", rules, grace=0.35)
    seq.press(start, at=1.0)
    seq.check_within(1.0, 1.3, "pump_a startar", lambda: pump_a._running)
    seq.check_within(1.0, 32.0, "Satsen är klar: tanken tömd och done_lamp lyser", finished)
    seq.check(32.0, f"Tanken fick {A} liter A och {B - A} liter B", amounts(1))


def two_batches():
    one_batch()
    seq.press(start, at=33.0)
    seq.check_within(45.0, 66.0, "Andra satsen är klar", finished)
    seq.check(66.0, "Båda satserna fick rätt mängder", amounts(2))


def press_during_batch():
    one_batch()
    seq.press(start, at=14.0)  # under omrörningen
    seq.press(start, at=22.0)  # medan tanken töms


def machines_off():
    return not (pump_a._running or pump_b._running or mixer._running)


def cancel():
    seq.press(start, at=1.0)
    seq.press(stop, at=4.0)  # medan pump_a fyller
    seq.check(4.4, "Pumpar och omrörare stannar när man avbryter", machines_off, optional=True)
    seq.check_within(4.4, 9.0, "Tanken töms", lambda: tank._level < 5, optional=True)
    seq.press(start, at=10.0)
    seq.check_within(10.0, 10.4, "En ny sats kan startas", lambda: pump_a._running, optional=True)
    seq.press(stop, at=24.0)  # under omrörningen
    seq.check(24.4, "Omröraren stannar när man avbryter", machines_off, optional=True)
    seq.check_within(24.4, 36.0, "Tanken töms igen", lambda: tank._level < 5, optional=True)


level.scenario("En sats", one_batch)
level.scenario("Två satser", two_batches)
level.scenario("Start under en pågående sats", press_during_batch, stars=2)
level.scenario("Satsen avbryts", cancel)

level.hint("Rita sekvensen som en lista med steg: 0 vänta, 1 fyll A, 2 fyll B, 3 rör om, 4 töm. "
           "Vad gör att man går till nästa steg?")
level.hint("Bara steg 0 ska bry sig om start_button.")
level.hint("Tiden i steg 3: spara mix_start = level.time när du GÅR IN i steget, och gå vidare när "
           "level.time - mix_start >= 5.")
