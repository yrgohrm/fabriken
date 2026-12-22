"""Nivå 1-8: Hissen upp och ner. Begrepp: en längre följd av instruktioner, räkna ut väntetider."""
from fabriken.components import Elevator, Lamp, Stopwatch
from fabriken.level import Level

level = Level(
    id="1-8",
    title="Hissen upp och ner",
    description=(
        "Hissen står på våning 1. Kör den till våning 3 och stoppa. Stå still i 2 sekunder så att "
        "lasten hinner av. Kör sedan ner till våning 2 och stoppa där.\n\n"
        "Det tar 2 sekunder att åka en våning.\n\n"
        "Extra: låt unload_lamp lysa bara medan hissen står still på våning 3."
    ),
)

elevator = level.add(Elevator("elevator", 5, 2, floors=3, floor_h=4, speed=0.5))
lamp = level.add(Lamp("unload_lamp", 10, 3, color="yellow", label="Lossning"))
log = {"lit_at_3": False, "wrong": False}


def lamp_only_at_3():
    return lamp._periods and not lamp._on and not log["wrong"] and log["lit_at_3"]


def watch_lamp():
    """Antecknar när lampan lyser rätt och fel. Körs i varje tidssteg av stoppuret nedan."""
    if lamp._on:
        if elevator._floor() == 3 and not elevator._moving():
            log["lit_at_3"] = True
        else:
            log["wrong"] = True
    return False


level.add(Stopwatch(watch_lamp))
level.fail_if("Hissen körde förbi översta eller nedersta våningen!", lambda: elevator._overrun)
level.goal("Hissen har stannat på våning 3", lambda: elevator._visits[:1] == [3])
level.goal("Hissen står still på våning 2",
           lambda: elevator._visits[-1:] == [2] and elevator._floor() == 2 and not elevator._moving())
level.goal("unload_lamp lyser bara när hissen står på våning 3", lamp_only_at_3, optional=True)

level.hint("Från våning 1 till våning 3 är det två våningar. Hur många sekunder tar det?")
level.hint("Upp: level.elevator.move_up(), wait(4), level.elevator.stop()")
level.hint("Efter pausen: level.elevator.move_down(), vänta tiden för EN våning, stoppa.")
