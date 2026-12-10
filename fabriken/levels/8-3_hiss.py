"""Nivå 8-3 (projekt): Hiss med tre våningar. Tillståndsmaskin, listor (kö av anrop)."""
from fabriken.components import Button, Display, Elevator, Stopwatch
from fabriken.level import Level
from fabriken.sequence import TestSequence

level = Level(
    id="8-3",
    title="Hiss med tre våningar",
    mode="plc",
    time_limit=60,
    description=(
        "Projekt. Ett tryck på call_1, call_2 eller call_3 ska skicka hissen till den våningen. Motorn: "
        "elevator_up / elevator_down. at_floor_N är True när korgen står vid våning N – stanna där och "
        "stå still minst 1 sekund (dörrarna). Anrop som görs medan hissen åker ska inte glömmas bort.\n\n"
        "Extra: floor_display visar vilken våning hissen senast var vid.\n\n"
        "Rekord: hur snabbt klarar hissen testfallet \"Tre anrop på en gång\"?"
    ),
)

elevator = level.add(Elevator("elevator", 3, 1, floors=3, floor_h=4))
calls = []
for k in (1, 2, 3):
    y = elevator.floor_y(k) + 2
    calls.append(level.add(Button(f"call_{k}", 7, y, color="yellow", label=f"Våning {k}")))
display = level.add(Display("floor_display", 9, 2, label="Våning", decimals=0, width=2))
seq = level.add(TestSequence())
watch = level.add(Stopwatch(lambda: all(f in elevator._visits for f in (1, 2, 3))))
last = {"floor": 1}

level.fail_if("Motorn fick köra åt båda hållen samtidigt!", lambda: elevator._both)
level.fail_if("Hissen körde förbi översta eller nedersta våningen!", lambda: elevator._overrun)


def stopped_at(k):
    return lambda: elevator._floor() == k and not elevator._moving() and elevator._visits[-1:] == [k]


def visited(*floors, after=0):
    return lambda: all(f in elevator._visits[after:] for f in floors)


def display_ok():
    f = elevator._floor()
    if f is not None:
        last["floor"] = f
    return display.shows(last["floor"], 0)


def common():
    last["floor"] = 1
    seq.always("floor_display visar senaste våningen", display_ok, start=0.3, grace=0.3, optional=True)


def trips():
    common()
    seq.press(calls[2], at=1.0)
    seq.check_within(1.0, 7.0, "Hissen stannar på våning 3", stopped_at(3))
    seq.press(calls[0], at=8.0)
    seq.check_within(8.0, 14.0, "Hissen stannar på våning 1", stopped_at(1))
    seq.press(calls[1], at=15.0)
    seq.check_within(15.0, 19.0, "Hissen stannar på våning 2", stopped_at(2))
    seq.check_during(19.5, 21.0, "Hissen står kvar", lambda: not elevator._moving())


def same_floor():
    common()
    seq.press(calls[0], at=1.0)
    seq.check_during(1.0, 3.0, "Hissen står still när man anropar våningen den redan är på",
                     lambda: not elevator._moving())


def many_calls():
    common()
    seq.press(calls[2], at=1.0)
    seq.press(calls[1], at=1.5)
    seq.press(calls[0], at=2.0)
    seq.check_within(1.0, 20.0, "Hissen har stannat på alla tre anropade våningar", visited(1, 2, 3))


def call_while_moving():
    common()
    seq.press(calls[2], at=1.0)
    seq.press(calls[0], at=3.0)
    seq.check_within(1.0, 8.0, "Hissen kommer fram till våning 3", visited(3))
    seq.check_within(3.0, 16.0, "Hissen kommer sedan tillbaka till våning 1", stopped_at(1))


level.scenario("Tre resor", trips)
level.scenario("Anrop till samma våning", same_floor)
level.scenario("Tre anrop på en gång", many_calls, stars=2)
level.scenario("Anrop medan hissen åker", call_while_moving, stars=2)

level.score("Tid för tre anrop", "s", lambda: watch.time - 1.0, scenario="Tre anrop på en gång")

level.hint("Rita tillståndsdiagrammet: STÅR STILL, ÅKER UPP, ÅKER NER. Vad gör att hissen byter tillstånd?")
level.hint("Spara anropen i en lista: mem.calls = [] första scanningen, och mem.calls.append(k) när call_k trycks "
           "(om k inte redan finns i listan).")
level.hint("Framme: ta bort våningen ur listan och spara mem.wait_until = io.time + 1. Åk inte vidare förrän tiden gått.")
level.hint("Målet är mem.calls[0]. Jämför med våningen hissen senast var vid (spara den i mem) för att välja riktning.")
