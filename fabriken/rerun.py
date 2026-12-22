"""Omkörning vid klick: när någon klickar på en grind eller knapp körs elevens program igen.

I pass 3 är elevens program en enda if-sats som körs en gång. Utan omkörning skulle inget hända när man
öppnar grinden i fönstret efteråt. Nivåer som slagit på ``level.rerun_on_click(...)`` börjar därför om med
de nya lägena på knappar och grindar, och programmet körs igen från början.

Omkörningen väntar alltid tills programmet är slut. Ett program med en egen ``while True:`` körs därför
aldrig om – det läser ju av knapparna själv.
"""

import sys
import threading
import tokenize
import traceback

from .components import Button, Gate, ObstacleSensor, Switch
from .engine import Simulation
from .errors import safe_print
from .level import load_level

# Det man kan ändra med musen, och som ska följa med till nästa körning
INPUTS = {Button: ("_pressed", "_locked"), Gate: ("_closed",), Switch: ("_on",), ObstacleSensor: ("_blocked",)}


def _student_frame():
    """Den ram på stacken där elevens fil körs, eller None."""
    frame = sys._getframe()
    while frame is not None:
        if frame.f_code.co_name == "<module>" and frame.f_globals.get("__name__") == "__main__":
            return frame
        frame = frame.f_back
    return None


class Rerunner:
    """Skapas av start_level() i elevens tråd. ``changed`` och ``tick`` anropas från fönstrets tråd."""

    def __init__(self, sim, path):
        self.sim = sim
        self.path = path
        with tokenize.open(path) as f:  # det som kördes nu, även om filen ändras under tiden
            self.code = compile(f.read(), path, "exec")
        # I Thonny lever huvudtråden vidare när programmet är slut. Därför räcker det inte att fråga om
        # tråden lever – vi tittar efter om elevens fil fortfarande finns på stacken.
        self.main_id = threading.get_ident()
        self.frame = _student_frame()
        self.thread = None
        self.started = False  # har programmet anropat start_level() i den här omkörningen?
        self.pending = None

    def finished(self):
        """True när elevens program har kört klart."""
        if self.thread is not None:
            return not self.thread.is_alive()
        frame = sys._current_frames().get(self.main_id)
        while frame is not None:
            if frame is self.frame:
                return False
            frame = frame.f_back
        self.frame = None
        return True

    def changed(self, component):
        """Någon har klickat på en komponent."""
        self.pending = f"{component.name} ändrades – programmet körs igen"

    def tick(self):
        """Kör om programmet om något ändrats och det är klart. Returnerar den nya simuleringen, eller None."""
        if self.pending is None or not self.finished():
            return None
        reason, self.pending = self.pending, None
        old = self.sim
        sim = Simulation(load_level(old.level.id), old.scenario_index, quiet=True)
        for c in old.level.components:
            for attr in INPUTS.get(type(c), ()):
                setattr(sim.level.component(c.name), attr, getattr(c, attr))
        sim.level.on_rerun()
        sim.trigger = reason
        sim.sim_thread = old.sim_thread
        sim.test_results, sim.stars = old.test_results, old.stars
        sim.hints, sim.record = old.hints, old.record
        old.close()
        self.sim = sim
        self.started = False
        safe_print(f"\n↻ {reason}")
        self.thread = threading.Thread(target=self._run, name="Elevens program", daemon=True)
        self.thread.start()
        return sim

    def _run(self):
        try:
            exec(self.code, {"__name__": "__main__", "__file__": self.path})
        except SystemExit:
            pass
        except BaseException as e:  # noqa: BLE001 - visas som vanligt i Thonny
            traceback.print_exception(type(e), e, e.__traceback__.tb_next)
